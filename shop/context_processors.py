from django.utils.functional import SimpleLazyObject

from .cart import cart_summary
from .wishlist import wishlist_products


def shopping(request):
    return {
        'bag_count': SimpleLazyObject(lambda: cart_summary(request)['bag_count']),
        'saved_product_ids': SimpleLazyObject(lambda: set(wishlist_products(request).values_list('pk', flat=True))),
    }
