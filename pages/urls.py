
from django.contrib.auth import views as auth_views
from django.urls import path

from shop.views import CatalogView
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', CatalogView.as_view(), name='shop'),
    path('bestseller/', views.bestseller, name='bestseller'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('search/', views.search, name='search'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('account/orders/', views.orders, name='orders'),
    path('account/register/', views.register, name='register'),
    path('account/login/', views.AccountLoginView.as_view(), name='login'),
    path('account/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
