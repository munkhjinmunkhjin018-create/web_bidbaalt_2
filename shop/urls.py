from django.urls import path

from . import views

app_name = 'shop'

urlpatterns = [
    path('category/<slug:slug>/', views.category_detail, name='category'),
    path('product/<int:pk>/', views.product_detail, name='product'),
    path('product/<int:pk>/wishlist/', views.toggle_wishlist, name='toggle_wishlist'),
    path('manage/', views.ProductListView.as_view(), name='manage'),
    path('manage/add/', views.ProductCreateView.as_view(), name='product_create'),
    path('manage/<int:pk>/edit/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('manage/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
    path('subscribe/', views.subscribe, name='subscribe'),
    path('bag/', views.bag_detail, name='bag'),
    path('bag/drawer/', views.bag_drawer, name='bag_drawer'),
    path('bag/<int:pk>/', views.change_bag, name='change_bag'),
    path('checkout/', views.checkout, name='checkout'),
]
