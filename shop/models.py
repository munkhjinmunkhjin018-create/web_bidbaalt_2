from decimal import Decimal
from uuid import uuid4

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['position', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField()
    shade = models.CharField(max_length=60, blank=True)
    finish = models.CharField(max_length=60, blank=True)
    application = models.TextField(blank=True)
    stock = models.PositiveIntegerField(default=25)
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    image = models.ImageField(upload_to='products/', blank=True)
    static_image = models.CharField(max_length=160, blank=True)
    image_alt = models.CharField(max_length=120, blank=True)
    position = models.PositiveSmallIntegerField(default=0)
    show_in_shop = models.BooleanField(default=True)
    fall_collection = models.BooleanField(default=False)
    bestseller_position = models.PositiveSmallIntegerField(null=True, blank=True)
    search_position = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['position', 'pk']

    def __str__(self):
        return self.name


class CustomerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    address = models.CharField(max_length=240, blank=True)
    marketing_email = models.BooleanField(default=False)
    wishlist = models.ManyToManyField(Product, blank=True, related_name='saved_by')

    class Meta:
        ordering = ['user__username']

    def __str__(self):
        return self.user.get_username()


class NewsletterSubscription(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.email


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shopping_cart')
    checkout_token = models.UUIDField(default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return f'Bag for {self.user}'


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['pk']
        constraints = [models.UniqueConstraint(fields=['cart', 'product'], name='one_cart_item_per_product')]

    def __str__(self):
        return f'{self.quantity} × {self.product}'


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'

    class PaymentMethod(models.TextChoices):
        DEMO = 'demo', 'Demo payment'
        DELIVERY = 'delivery', 'Cash on delivery'

    class PaymentStatus(models.TextChoices):
        UNPAID = 'unpaid', 'Unpaid'
        DEMO_COMPLETE = 'demo_complete', 'Demo payment confirmed'
        PAID = 'paid', 'Paid'

    checkout_token = models.UUIDField(default=uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    address = models.CharField(max_length=240)
    recipient = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=80, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    shipping = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    payment_method = models.CharField(max_length=12, choices=PaymentMethod.choices, blank=True)
    payment_status = models.CharField(max_length=16, choices=PaymentStatus.choices, default=PaymentStatus.UNPAID)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return f'Order #{self.pk}'

    @property
    def total(self):
        return self.shipping + sum(item.subtotal for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['pk']

    def __str__(self):
        return f'{self.quantity} × {self.name}'

    @property
    def subtotal(self):
        return self.price * self.quantity
