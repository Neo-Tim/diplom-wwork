"""
Регистрация моделей в админ-панели Django.
"""

from django.contrib import admin
from .models import Category, Product, Review, Favorite, CartItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Админка для категорий."""

    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Админка для товаров."""

    list_display = ('name', 'category', 'price', 'in_stock', 'created_at')
    list_filter = ('category', 'in_stock')
    search_fields = ('name', 'description')
    list_editable = ('in_stock',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Админка для отзывов."""

    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Админка для избранного."""

    list_display = ('user', 'product', 'added_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """Админка для корзины."""

    list_display = ('product', 'user', 'session_key', 'quantity', 'added_at')
