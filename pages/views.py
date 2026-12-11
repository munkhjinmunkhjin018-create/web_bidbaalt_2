from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from shop.cart import save_guest_cart
from shop.forms import ProfileForm
from shop.models import CustomerProfile, Product
from shop.wishlist import save_guest_wishlist, wishlist_products


def home(request):
    return render(request, 'pages/index.html', {
        'active_page': 'home',
        'fall_products': Product.objects.filter(fall_collection=True),
        'bestsellers': Product.objects.filter(bestseller_position__isnull=False).order_by('bestseller_position', 'pk')[:4],
    })


def bestseller(request):
    products = Product.objects.filter(bestseller_position__isnull=False).order_by('bestseller_position', 'pk')
    return render(request, 'pages/bestseller.html', {'active_page': 'bestseller', 'products': products})


def wishlist(request):
    products = wishlist_products(request).select_related('category')
    return render(request, 'pages/wishlist.html', {'active_page': 'wishlist', 'products': products})


def search(request):
    query = request.GET.get('q', '').strip()[:120]
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query)
        )
    else:
        products = Product.objects.filter(search_position__isnull=False).order_by('search_position', 'pk')
    template = 'pages/search_products.html' if request.GET.get('partial') == '1' else 'pages/search.html'
    return render(request, template, {
        'active_page': 'search', 'query': query, 'products': products[:60],
        'return_path': reverse('search') + ('?' + urlencode({'q': query}) if query else ''),
    })


def profile(request):
    customer_profile = None
    if request.user.is_authenticated:
        customer_profile = CustomerProfile.objects.filter(user=request.user).first()
    return render(request, 'pages/profile.html', {
        'customer_profile': customer_profile,
        'active_account_page': 'profile',
    })


@login_required
def orders(request):
    return render(request, 'pages/orders.html', {
        'orders': request.user.orders.prefetch_related('items__product'),
        'active_account_page': 'orders',
    })


@login_required
@require_http_methods(['GET', 'POST'])
def edit_profile(request):
    customer_profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=customer_profile, initial={'email': request.user.email},
    )
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            form.save()
            request.user.email = form.cleaned_data['email']
            request.user.save(update_fields=['email'])
        messages.success(request, 'Your profile was updated.')
        return redirect('profile')
    return render(request, 'pages/account_form.html', {'heading': 'Edit profile', 'form': form})


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('profile')
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        save_guest_wishlist(request)
        save_guest_cart(request)
        messages.success(request, 'Your account was created.')
        return redirect('profile')
    return render(request, 'pages/account_form.html', {
        'heading': 'Create account', 'form': form, 'registering': True,
    })


class AccountLoginView(LoginView):
    template_name = 'pages/login.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        save_guest_wishlist(self.request)
        save_guest_cart(self.request)
        return response
