from .models import CustomerProfile, Product


def wishlist_products(request):
    if request.user.is_authenticated:
        return Product.objects.filter(saved_by__user=request.user)
    return Product.objects.filter(pk__in=request.session.get('wishlist', []))


def save_guest_wishlist(request):
    product_ids = request.session.get('wishlist', [])
    if product_ids:
        profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
        products = Product.objects.filter(pk__in=product_ids)
        profile.wishlist.add(*products)
        request.session.pop('wishlist', None)
