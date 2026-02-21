"""
URL-маршруты приложения shop.
"""

from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('cart/add/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('profile/', views.profile, name='profile'),
    path('favorite/add/<int:product_id>/', views.favorite_add, name='favorite_add'),
    path('favorite/remove/<int:product_id>/', views.favorite_remove, name='favorite_remove'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    # Авторизация
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='shop/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
