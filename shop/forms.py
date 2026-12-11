from django import forms

from .cart import MAX_QUANTITY
from .models import CustomerProfile, Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ('category', 'name', 'slug', 'description', 'shade', 'finish', 'application', 'price', 'stock', 'image', 'image_alt',
                  'position', 'show_in_shop', 'fall_collection', 'bestseller_position', 'search_position')


class ProfileForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = CustomerProfile
        fields = ('email', 'address', 'marketing_email')


class NewsletterForm(forms.Form):
    email = forms.EmailField()


class QuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=0, max_value=MAX_QUANTITY)


class CheckoutForm(forms.Form):
    first_name = forms.CharField(max_length=59, widget=forms.TextInput(attrs={'autocomplete': 'given-name'}))
    last_name = forms.CharField(max_length=60, widget=forms.TextInput(attrs={'autocomplete': 'family-name'}))
    email = forms.EmailField(label='Contact email', widget=forms.EmailInput(attrs={'autocomplete': 'email'}))
    phone = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel'}))
    country = forms.CharField(max_length=80, widget=forms.TextInput(attrs={'autocomplete': 'country-name'}))
    city = forms.CharField(max_length=80, widget=forms.TextInput(attrs={'autocomplete': 'address-level2'}))
    address = forms.CharField(max_length=240, widget=forms.TextInput(attrs={'autocomplete': 'street-address'}))
    postal_code = forms.CharField(label='ZIP / postal code', max_length=20,
                                 widget=forms.TextInput(attrs={'autocomplete': 'postal-code'}))
    token = forms.UUIDField(widget=forms.HiddenInput)

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not all(char in '+-(). ' or char.isascii() and char.isdigit() for char in phone):
            raise forms.ValidationError('Enter a valid phone number.')
        if not 7 <= sum(char.isdigit() for char in phone) <= 15:
            raise forms.ValidationError('Enter a phone number with 7 to 15 digits.')
        return phone
