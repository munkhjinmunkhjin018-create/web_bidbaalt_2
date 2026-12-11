from decimal import Decimal
from uuid import uuid4

from django.db import transaction

from .models import Cart, Product

DEMO_SHIPPING = Decimal('0.00')
MAX_QUANTITY = 99


def current_cart(request):
    if request.user.is_authenticated:
        return Cart.objects.filter(user=request.user).first()
    return None


def combined_quantities(request, cart):
    quantities = {int(pk): quantity for pk, quantity in request.session.get('bag', {}).items()}
    if cart:
        for pk, quantity in cart.items.values_list('product_id', 'quantity'):
            quantities[pk] = max(quantity, quantities.get(pk, 0))
    return quantities


def cart_summary(request, cart=None, *, locked=False):
    if cart is None:
        cart = current_cart(request)
    quantities = combined_quantities(request, cart)
    products = Product.objects.filter(pk__in=quantities).order_by('pk')
    if locked:
        products = products.select_for_update()
    items = [
        {'product': product, 'quantity': quantities[product.pk],
         'subtotal': product.price * quantities[product.pk]}
        for product in products
    ]
    subtotal = sum((item['subtotal'] for item in items), Decimal('0'))
    return {
        'items': items,
        'bag_count': sum(item['quantity'] for item in items),
        'subtotal': subtotal,
        'shipping': DEMO_SHIPPING,
        'total': subtotal + DEMO_SHIPPING,
    }


def lock_cart(request):
    token = request.session.get('checkout_token')
    defaults = {'checkout_token': token} if token else {}
    return Cart.objects.select_for_update().get_or_create(user=request.user, defaults=defaults)[0]


def transfer_guest_items(request, cart):
    guest_bag = request.session.get('bag', {})
    existing = dict(cart.items.values_list('product_id', 'quantity'))
    for pk in Product.objects.filter(pk__in=guest_bag).order_by('pk').values_list('pk', flat=True):
        quantity = guest_bag[str(pk)]
        if quantity > existing.get(pk, 0):
            cart.items.update_or_create(product_id=pk, defaults={'quantity': quantity})


def clear_session_bag(request):
    request.session.pop('bag', None)
    request.session.pop('checkout_token', None)


def refresh_checkout_token(cart):
    cart.checkout_token = uuid4()
    cart.save(update_fields=['checkout_token'])


def save_guest_cart(request):
    if request.session.get('bag'):
        with transaction.atomic():
            cart = lock_cart(request)
            transfer_guest_items(request, cart)
            refresh_checkout_token(cart)
        clear_session_bag(request)
