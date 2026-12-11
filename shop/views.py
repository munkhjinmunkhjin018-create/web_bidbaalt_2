import logging
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db import OperationalError, transaction
from django.db.models import F, Prefetch
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .cart import (
    MAX_QUANTITY, cart_summary, clear_session_bag, current_cart, lock_cart,
    refresh_checkout_token, transfer_guest_items,
)
from .forms import CheckoutForm, NewsletterForm, ProductForm, QuantityForm
from .models import Category, CustomerProfile, NewsletterSubscription, Order, OrderItem, Product
from .recommendations import similar_products
from .wishlist import wishlist_products

logger = logging.getLogger(__name__)


class CatalogView(ListView):
    template_name = 'pages/shop.html'
    context_object_name = 'categories'
    extra_context = {'active_page': 'shop'}

    def get_queryset(self):
        products = Product.objects.filter(show_in_shop=True)
        return Category.objects.prefetch_related(Prefetch('products', queryset=products))


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    return render(request, 'pages/shop.html', {'categories': [category], 'active_page': 'shop'})


def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related('category'), pk=pk)
    candidates = Product.objects.select_related('category').exclude(pk=product.pk)
    recommendations = []
    recommendation_error = False
    try:
        recommendations = similar_products(product, list(candidates))
    except (ImportError, OSError, ValueError, RuntimeError):
        logger.exception('Could not recommend products for product %s', product.pk)
        recommendation_error = True

    return render(request, 'shop/product_detail.html', {
        'product': product, 'recommendations': recommendations,
        'recommendation_error': recommendation_error,
        'max_quantity': min(product.stock, MAX_QUANTITY),
    })


class StaffProductMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Product
    success_url = reverse_lazy('shop:manage')

    def has_permission(self):
        return self.request.user.is_staff and super().has_permission()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class ProductListView(StaffProductMixin, ListView):
    permission_required = 'shop.view_product'
    template_name = 'shop/manage.html'
    context_object_name = 'products'
    queryset = Product.objects.select_related('category')


class ProductCreateView(StaffProductMixin, CreateView):
    permission_required = ('shop.view_product', 'shop.add_product')
    form_class = ProductForm
    template_name = 'shop/product_form.html'
    success_message = 'Product created.'


class ProductUpdateView(StaffProductMixin, UpdateView):
    permission_required = ('shop.view_product', 'shop.change_product')
    form_class = ProductForm
    template_name = 'shop/product_form.html'
    success_message = 'Product updated.'


class ProductDeleteView(StaffProductMixin, DeleteView):
    permission_required = ('shop.view_product', 'shop.delete_product')
    template_name = 'shop/product_confirm_delete.html'
    success_message = 'Product deleted.'


def return_to(request, fallback):
    target = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        return HttpResponseRedirect(target)
    return redirect(fallback)


@require_POST
def toggle_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    remove = request.POST.get('action') == 'remove'
    if request.user.is_authenticated:
        profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
        if remove:
            profile.wishlist.remove(product)
        else:
            profile.wishlist.add(product)
    else:
        product_ids = set(wishlist_products(request).values_list('pk', flat=True))
        if remove:
            product_ids.discard(pk)
        else:
            product_ids.add(pk)
        request.session['wishlist'] = sorted(product_ids)

    if remove:
        messages.success(request, 'Removed from your wishlist.')
    else:
        messages.success(request, 'Saved to your wishlist.')
    return return_to(request, 'wishlist')


@require_POST
def subscribe(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        NewsletterSubscription.objects.get_or_create(email=form.cleaned_data['email'].lower())
        messages.success(request, 'Thanks for subscribing!')
    else:
        messages.error(request, 'Enter a valid email address.')
    return return_to(request, 'home')


def bag_detail(request):
    return render(request, 'shop/bag.html', cart_summary(request))


@never_cache
def bag_drawer(request):
    return render(request, 'shop/bag_drawer.html', cart_summary(request))


def requested_quantity(request, product, current, quantity, step):
    if step:
        quantity = max(0, current + int(step))
    elif 'quantity' not in request.POST or request.POST.get('mode') == 'add':
        quantity += current
    if quantity > current and quantity > min(product.stock, MAX_QUANTITY):
        raise ValidationError(f'Only {min(product.stock, MAX_QUANTITY)} available for {product.name}.')
    return quantity


@require_POST
def change_bag(request, pk):
    product = get_object_or_404(Product, pk=pk)
    step = request.POST.get('step', '')
    form = QuantityForm({'quantity': request.POST.get('quantity', 1)})
    if step not in ('', '-1', '1') or not form.is_valid():
        messages.error(request, f'Enter a quantity from 0 to {MAX_QUANTITY}.')
        return return_to(request, 'shop:bag')

    submitted = form.cleaned_data['quantity']
    try:
        if request.user.is_authenticated:
            with transaction.atomic():
                cart = lock_cart(request)
                transfer_guest_items(request, cart)
                items = cart.items.filter(product=product)
                current = items.values_list('quantity', flat=True).first() or 0
                quantity = requested_quantity(request, product, current, submitted, step)
                if quantity:
                    cart.items.update_or_create(product=product, defaults={'quantity': quantity})
                else:
                    items.delete()
                refresh_checkout_token(cart)
            clear_session_bag(request)
        else:
            key = str(pk)
            bag = request.session.get('bag', {})
            quantity = requested_quantity(request, product, bag.get(key, 0), submitted, step)
            if quantity:
                bag[key] = quantity
            else:
                bag.pop(key, None)
            request.session['bag'] = bag
            request.session['checkout_token'] = str(uuid4())
    except ValidationError as error:
        messages.error(request, error.message)
    except OperationalError as error:
        if 'locked' not in str(error).lower():
            raise
        messages.error(request, 'The shop is busy. Please try updating your bag again.')
    else:
        if quantity:
            messages.success(request, f'{product.name} is in your bag.')
        else:
            messages.success(request, f'{product.name} was removed from your bag.')
    return return_to(request, 'shop:bag')


@login_required
@require_http_methods(['GET', 'POST'])
def checkout(request):
    cart = current_cart(request)
    summary = cart_summary(request, cart)
    token = cart.checkout_token if cart else request.session.get('checkout_token')
    if not summary['items'] or not token:
        return redirect('shop:bag')

    profile = CustomerProfile.objects.filter(user=request.user).first()
    form = CheckoutForm(
        request.POST if request.method == 'POST' else None,
        initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'address': profile.address if profile else '',
            'token': token,
        },
    )
    if request.method == 'POST' and form.is_valid():
        try:
            order = place_order(request, form.cleaned_data)
        except ValidationError as error:
            form.add_error(None, error)
        except OperationalError as error:
            if 'locked' not in str(error).lower():
                raise
            form.add_error(None, 'The shop is busy. Please try placing your order again.')
        else:
            clear_session_bag(request)
            messages.success(request, f'Demo order #{order.pk} was placed.')
            return redirect('orders')
    return render(request, 'shop/checkout.html', {'form': form, **summary})


@transaction.atomic
def place_order(request, details):
    cart = lock_cart(request)
    if str(cart.checkout_token) != str(details['token']):
        raise ValidationError('Your bag changed. Go back to the bag and reopen checkout.')

    transfer_guest_items(request, cart)
    summary = cart_summary(request, cart, locked=True)
    if not summary['items']:
        raise ValidationError('Your bag is empty.')

    delivery = {field: details[field] for field in ('email', 'phone', 'address', 'city', 'country', 'postal_code')}
    order = Order.objects.create(
        user=request.user, checkout_token=cart.checkout_token, shipping=summary['shipping'],
        recipient=f"{details['first_name']} {details['last_name']}",
        payment_method=Order.PaymentMethod.DEMO, payment_status=Order.PaymentStatus.DEMO_COMPLETE,
        **delivery,
    )
    lines = []
    for item in summary['items']:
        product = item['product']
        quantity = item['quantity']
        updated = Product.objects.filter(pk=product.pk, stock__gte=quantity).update(stock=F('stock') - quantity)
        if not updated:
            raise ValidationError(f'There is not enough stock for {product.name}. Update your bag and try again.')
        lines.append(OrderItem(order=order, product=product, name=product.name, price=product.price, quantity=quantity))
    OrderItem.objects.bulk_create(lines)
    cart.items.all().delete()
    refresh_checkout_token(cart)
    return order
