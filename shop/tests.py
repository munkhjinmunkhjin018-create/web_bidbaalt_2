from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Cart, Category, CustomerProfile, NewsletterSubscription, Order, Product


@override_settings(STORAGES={
    **settings.STORAGES,
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class CatalogTestCase(TestCase):
    fixtures = ['catalog']


class CatalogTests(CatalogTestCase):
    def test_previous_pages_and_fixture(self):
        for route in ('home', 'shop', 'bestseller', 'wishlist', 'search', 'profile'):
            with self.subTest(route=route):
                self.assertContains(self.client.get(reverse(route)), 'pages/style.css')
        self.assertEqual(Category.objects.count(), 5)
        self.assertEqual(Product.objects.count(), 28)
        self.assertContains(self.client.get(reverse('shop')), 'class="shop-item"', count=20)
        self.assertContains(self.client.get(reverse('bestseller')), 'class="bestseller-product"', count=16)

    def test_search_reads_database_and_keeps_full_return_url(self):
        response = self.client.get(reverse('search'), {'q': 'cuticle serum', 'partial': '1'})
        self.assertContains(response, 'Cuticle Serum')
        self.assertContains(response, 'value="/search/?q=cuticle+serum"')
        self.assertNotContains(response, 'Ruby Crush')
        self.assertNotContains(response, '<html')

    def test_navbar_uses_parcel_png_for_bag(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, '<img class="bag-logo" src="/static/pages/logo/parcel.png" alt="">')

    def test_detail_displays_real_recommendations(self):
        product = Product.objects.get(slug='ruby-crush')
        response = self.client.get(reverse('shop:product', args=[product.pk]))
        self.assertContains(response, '<style id="product-detail-styles">')
        self.assertContains(response, 'class="detail-swatch"')
        self.assertContains(response, 'YOU MAY ALSO LIKE')
        self.assertContains(response, 'Ruby red')
        self.assertContains(response, 'How to apply')
        self.assertContains(response, '25 in stock')
        self.assertContains(response, 'id="product-quantity"')
        self.assertIn('dark-academia', [item.slug for item in response.context['recommendations']])
        self.assertNotIn(product, response.context['recommendations'])

    @patch('shop.views.similar_products', side_effect=ValueError('empty vocabulary'))
    def test_recommendation_failure_keeps_detail_available(self, _):
        product = Product.objects.get(slug='ruby-crush')
        with self.assertLogs('shop.views', level='ERROR'):
            response = self.client.get(reverse('shop:product', args=[product.pk]))
        self.assertContains(response, 'Recommendations are temporarily unavailable.')

    def test_missing_product_and_category_render_custom_404(self):
        for route, argument in [('shop:product', 9999), ('shop:category', 'missing')]:
            with self.subTest(route=route):
                response = self.client.get(reverse(route, args=[argument]))
                self.assertContains(response, 'Page not found', status_code=404)
                self.assertTemplateUsed(response, '404.html')


class CustomerTests(CatalogTestCase):
    def setUp(self):
        self.product = Product.objects.get(slug='ruby-crush')
        self.user = get_user_model().objects.create_user('customer', password='demo-test-password')

    def checkout_data(self, client=None):
        client = client or self.client
        response = client.get(reverse('shop:checkout'))
        return {
            'first_name': 'Test', 'last_name': 'Customer', 'email': 'test@example.com',
            'phone': '+976 9911 2233', 'country': 'Mongolia', 'city': 'Ulaanbaatar',
            'address': 'Test street', 'postal_code': '14200',
            'token': response.context['form']['token'].value(),
        }

    def test_new_customer_can_register_sign_out_and_sign_in(self):
        register = reverse('register')
        login = reverse('login')
        profile = reverse('profile')
        self.assertContains(self.client.get(login), f'href="{register}"')

        password = 'Velvet-Quartz-Sparrow-57'
        response = self.client.post(register, {
            'username': 'new_customer',
            'password1': password,
            'password2': password,
        }, follow=True)
        self.assertContains(response, 'Your account was created.')
        self.assertEqual(response.wsgi_request.user.get_username(), 'new_customer')

        self.client.post(reverse('logout'))
        response = self.client.post(login, {'username': 'new_customer', 'password': 'wrong'})
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertTrue(response.context['form'].non_field_errors())

        response = self.client.post(login, {'username': 'new_customer', 'password': password}, follow=True)
        self.assertEqual(response.redirect_chain, [(profile, 302)])
        self.assertEqual(response.wsgi_request.user.get_username(), 'new_customer')

    def test_bag_checkout_and_order_history_preserve_price(self):
        bag_action = reverse('shop:change_bag', args=[self.product.pk])
        self.assertEqual(self.client.get(bag_action).status_code, 405)
        self.client.post(bag_action)
        self.client.post(bag_action, {'quantity': 2})
        self.client.post(bag_action, {'quantity': 100})
        self.assertContains(self.client.get(reverse('shop:bag')), '$24.00')
        checkout = reverse('shop:checkout')
        self.assertEqual(self.client.get(checkout).status_code, 302)
        self.client.force_login(self.user)
        data = self.checkout_data()
        self.client.post(bag_action)
        self.client.post(checkout, data)
        self.assertFalse(Order.objects.exists())
        data = self.checkout_data()
        data['total'] = '0.01'
        checkout_page = self.client.get(checkout)
        self.assertContains(checkout_page, '<style id="checkout-styles">')
        self.assertContains(checkout_page, 'USD $36.00')
        self.assertRedirects(self.client.post(checkout, data), reverse('orders'))
        self.client.post(checkout, data)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.get(user=self.user)
        item = order.items.get()
        self.assertEqual(item.quantity, 3)
        self.assertEqual(item.price, self.product.price)
        self.assertEqual(order.total, self.product.price * 3)
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertEqual(order.recipient, 'Test Customer')
        self.assertEqual(order.postal_code, '14200')
        self.assertFalse(Cart.objects.get(user=self.user).items.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 22)
        self.product.delete()
        history = self.client.get(reverse('orders'))
        self.assertContains(history, '$36.00')
        self.assertContains(history, 'Pending')
        self.assertContains(history, self.product.name)

    def test_bag_drawer_increases_decreases_and_removes_a_product(self):
        self.client.force_login(self.user)
        action = reverse('shop:change_bag', args=[self.product.pk])
        drawer = reverse('shop:bag_drawer')
        self.client.post(action, {'mode': 'add', 'quantity': 2})
        home = self.client.get(reverse('home'))
        self.assertContains(home, 'Shopping bag, 2 items')
        self.assertContains(home, '<span class="bag-count" aria-hidden="true">2</span>')
        self.assertContains(home, '<style id="bag-styles">')
        for step, quantity in ((1, 3), (-1, 2)):
            response = self.client.post(action, {'step': step, 'next': drawer}, follow=True)
            self.assertContains(response, f'data-bag-count="{quantity}"')
        response = self.client.post(action, {'quantity': 0, 'next': drawer}, follow=True)
        self.assertContains(response, 'Your bag is empty')
        self.assertContains(self.client.get(reverse('home')), '<span class="bag-count" aria-hidden="true" hidden>0</span>')
        self.assertFalse(Cart.objects.get(user=self.user).items.exists())

    def test_stock_shortage_preserves_cart_and_rolls_back_other_stock(self):
        self.client.force_login(self.user)
        other = Product.objects.get(slug='dark-academia')
        for product in (self.product, other):
            action = reverse('shop:change_bag', args=[product.pk])
            self.client.post(action, {'mode': 'add', 'quantity': 2})
        data = self.checkout_data()
        Product.objects.filter(pk=other.pk).update(stock=1)
        response = self.client.post(reverse('shop:checkout'), data)
        self.assertContains(response, 'There is not enough stock for Dark Academia')
        self.assertFalse(Order.objects.exists())
        self.assertEqual(Cart.objects.get(user=self.user).items.count(), 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 25)

    def test_other_users_cannot_checkout_or_view_each_others_orders(self):
        self.client.force_login(self.user)
        action = reverse('shop:change_bag', args=[self.product.pk])
        self.client.post(action)
        data = self.checkout_data()
        other_client = Client()
        other_client.force_login(get_user_model().objects.create_user('other'))
        self.assertContains(other_client.get(reverse('shop:bag_drawer')), 'Your bag is empty')
        other_client.post(action)
        response = other_client.post(reverse('shop:checkout'), data)
        self.assertContains(response, 'Your bag changed')
        self.assertFalse(Order.objects.exists())
        self.client.post(reverse('shop:checkout'), data)
        self.assertContains(other_client.get(reverse('orders')), 'You have no orders yet.')
        self.assertContains(other_client.get(reverse('shop:bag_drawer')), 'data-bag-count="1"')

    def test_orders_have_a_separate_protected_page_and_profile_has_no_bag_link(self):
        orders = reverse('orders')
        self.assertRedirects(self.client.get(orders), f"{reverse('login')}?next={orders}")
        self.client.force_login(self.user)
        self.client.post(reverse('shop:change_bag', args=[self.product.pk]))
        profile = self.client.get(reverse('profile'))
        self.assertContains(profile, f'href="{orders}"')
        self.assertContains(profile, '<style id="account-styles">')
        self.assertNotContains(profile, 'View bag')
        self.assertNotContains(profile, 'You have no orders yet.')
        history = self.client.get(orders)
        self.assertContains(history, f'href="{orders}" aria-current="page"')
        self.assertContains(history, '<style id="account-styles">')
        self.assertContains(history, 'You have no orders yet.')

    def test_wishlist_and_profile_belong_to_current_user(self):
        action = reverse('shop:toggle_wishlist', args=[self.product.pk])
        self.assertEqual(self.client.post(action).status_code, 302)
        self.client.force_login(self.user)
        self.client.post(action, {'action': 'save'})
        self.assertContains(self.client.get(reverse('wishlist')), self.product.name)
        self.client.post(action, {'action': 'remove'})
        self.assertNotContains(self.client.get(reverse('wishlist')), self.product.name)
        self.client.post(reverse('edit_profile'), {
            'email': 'customer@example.com', 'address': 'Test street', 'marketing_email': 'on',
        })
        self.assertEqual(CustomerProfile.objects.get(user=self.user).address, 'Test street')
        self.assertContains(self.client.get(reverse('profile')), 'customer@example.com')

    def test_guest_wishlist_and_bag_transfer_at_sign_in(self):
        wishlist = reverse('shop:toggle_wishlist', args=[self.product.pk])
        self.assertRedirects(self.client.post(wishlist), reverse('wishlist'))
        self.assertContains(self.client.get(reverse('wishlist')), self.product.name)
        self.client.post(reverse('shop:change_bag', args=[self.product.pk]))
        self.client.post(reverse('login'), {'username': self.user.username, 'password': 'demo-test-password'})
        profile = CustomerProfile.objects.get(user=self.user)
        self.assertIn(self.product, profile.wishlist.all())
        self.assertEqual(Cart.objects.get(user=self.user).items.get().quantity, 1)
        self.assertContains(self.client.get(reverse('shop')), 'Remove Ruby Crush from wishlist')

    def test_newsletter_validates_and_deduplicates_email(self):
        subscribe = reverse('shop:subscribe')
        for address in ('invalid', 'A@example.com', 'a@example.com'):
            self.client.post(subscribe, {'email': address})
        self.assertEqual(NewsletterSubscription.objects.get().email, 'a@example.com')

    def test_bag_rejects_post_without_csrf(self):
        client = Client(enforce_csrf_checks=True)
        action = reverse('shop:change_bag', args=[self.product.pk])
        self.assertEqual(client.post(action).status_code, 403)


class ProductManagementTests(CatalogTestCase):
    def test_staff_crud_and_upload(self):
        create = reverse('shop:product_create')
        self.assertEqual(self.client.get(create).status_code, 302)
        user = get_user_model().objects.create_user('customer')
        self.client.force_login(user)
        self.assertEqual(self.client.get(create).status_code, 403)
        user.is_staff = True
        user.save(update_fields=['is_staff'])
        self.assertEqual(self.client.get(create).status_code, 403)
        user.user_permissions.add(*Permission.objects.filter(content_type__app_label='shop', content_type__model='product'))

        category = Category.objects.get(slug='polish')
        data = {
            'category': category.pk, 'name': 'Sample Nail Polish', 'slug': 'sample-polish',
            'price': '-10', 'stock': 25, 'description': 'New glossy nail polish.', 'position': 7, 'show_in_shop': 'on',
        }
        response = self.client.post(create, data)
        self.assertIn('price', response.context['form'].errors)

        buffer = BytesIO()
        Image.new('RGB', (10, 10)).save(buffer, 'PNG')
        data['image'] = SimpleUploadedFile('sample.png', buffer.getvalue(), content_type='image/png')
        data['price'] = '12.50'
        with TemporaryDirectory() as directory, self.settings(MEDIA_ROOT=directory):
            response = self.client.post(create, data, follow=True)
            self.assertContains(response, 'Product created.')
            product = Product.objects.get(slug='sample-polish')
            self.assertTrue(product.image.storage.exists(product.image.name))
            self.assertContains(self.client.get(reverse('shop:product', args=[product.pk])), product.image.url)

        data.pop('image')
        data['name'] = 'Updated Nail Polish'
        response = self.client.post(reverse('shop:product_edit', args=[product.pk]), data, follow=True)
        self.assertContains(response, 'Product updated.')
        self.assertContains(self.client.get(reverse('shop:manage')), 'Updated Nail Polish')
        delete = reverse('shop:product_delete', args=[product.pk])
        self.assertEqual(self.client.get(delete).status_code, 200)
        self.assertTrue(Product.objects.filter(pk=product.pk).exists())
        response = self.client.post(delete, follow=True)
        self.assertContains(response, 'Product deleted.')
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())
