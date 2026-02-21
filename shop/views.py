"""
Представления (views) для интернет-магазина.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from django.contrib.auth import login

from .models import Category, Product, Review, Favorite, CartItem
from .forms import ReviewForm, RegisterForm
from .utils import get_cart_queryset, add_to_cart


def home(request):
    """Главная страница с категориями и избранными товарами."""
    categories = Category.objects.all()[:6]
    featured_products = Product.objects.filter(in_stock=True)[:6]
    return render(request, 'shop/index.html', {
        'categories': categories,
        'featured_products': featured_products,
    })


def shop(request):
    """Каталог товаров с фильтрацией по категории и поиском."""
    products = Product.objects.filter(in_stock=True).select_related('category')
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()

    if category_slug:
        products = products.filter(category__id=category_slug)
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    categories = Category.objects.all()
    return render(request, 'shop/shop.html', {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_slug,
    })


def product_detail(request, pk):
    """Карточка товара с формой отзыва и кнопкой покупки."""
    product = get_object_or_404(Product.objects.select_related('category'), pk=pk)
    reviews = product.reviews.select_related('user').all()[:20]
    related = Product.objects.filter(
        category=product.category,
        in_stock=True,
    ).exclude(pk=product.pk)[:4]

    # Проверка: в избранном ли товар (для авторизованных)
    in_favorites = False
    if request.user.is_authenticated:
        in_favorites = Favorite.objects.filter(
            user=request.user,
            product=product,
        ).exists()

    # Обработка формы отзыва
    review_form = ReviewForm()
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_review' and request.user.is_authenticated:
            form = ReviewForm(request.POST)
            if form.is_valid():
                Review.objects.create(
                    product=product,
                    user=request.user,
                    rating=form.cleaned_data['rating'],
                    text=form.cleaned_data['text'],
                )
                messages.success(request, 'Отзыв успешно добавлен!')
                return redirect('shop:product_detail', pk=product.pk)
            review_form = form
        elif action == 'add_to_cart':
            quantity = int(request.POST.get('quantity', 1))
            if quantity > 0 and product.in_stock:
                add_to_cart(request, product, quantity)
                messages.success(request, f'Товар "{product.name}" добавлен в корзину.')
                return redirect('shop:product_detail', pk=product.pk)
            else:
                messages.error(request, 'Некорректное количество или товар недоступен.')

    return render(request, 'shop/shop-single.html', {
        'product': product,
        'reviews': reviews,
        'related_products': related,
        'review_form': review_form,
        'in_favorites': in_favorites,
    })


def add_to_cart_view(request, product_id):
    """Добавить товар в корзину (отдельный endpoint для кнопки в каталоге)."""
    product = get_object_or_404(Product, pk=product_id)
    if product.in_stock:
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            add_to_cart(request, product, quantity)
            messages.success(request, f'Товар "{product.name}" добавлен в корзину.')
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url or 'shop:shop')


def cart_view(request):
    """Страница корзины: просмотр, изменение количества, удаление."""
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')

        if item_id and action:
            qs = get_cart_queryset(request)
            item = qs.filter(pk=item_id).first()
            if item:
                if action == 'update':
                    new_qty = int(request.POST.get('quantity', 1))
                    if new_qty > 0:
                        item.quantity = new_qty
                        item.save()
                        messages.success(request, 'Количество обновлено.')
                    else:
                        item.delete()
                        messages.info(request, 'Товар удалён из корзины.')
                elif action == 'remove':
                    item.delete()
                    messages.info(request, 'Товар удалён из корзины.')
        return redirect('shop:cart')

    cart_items = get_cart_queryset(request)
    return render(request, 'shop/cart.html', {'cart_items': cart_items})


@login_required
def profile(request):
    """Личный кабинет пользователя."""
    favorites = Favorite.objects.filter(user=request.user).select_related('product')
    return render(request, 'shop/profile.html', {'favorites': favorites})


@login_required
def favorite_add(request, product_id):
    """Добавить товар в избранное."""
    product = get_object_or_404(Product, pk=product_id)
    Favorite.objects.get_or_create(user=request.user, product=product)
    messages.success(request, f'Товар "{product.name}" добавлен в избранное.')
    next_url = request.GET.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('shop:product_detail', pk=product_id)


@login_required
def favorite_remove(request, product_id):
    """Удалить товар из избранного."""
    product = get_object_or_404(Product, pk=product_id)
    Favorite.objects.filter(user=request.user, product=product).delete()
    messages.info(request, f'Товар "{product.name}" удалён из избранного.')
    next_url = request.GET.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('shop:profile')


def register(request):
    """Простая регистрация: логин, почта, пароль дважды."""
    if request.user.is_authenticated:
        return redirect('shop:profile')
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна! Добро пожаловать.')
            return redirect('shop:profile')
    return render(request, 'shop/register.html', {'form': form})


def about(request):
    """Страница «О нас»."""
    return render(request, 'shop/about.html')


def contact(request):
    """Страница контактов."""
    return render(request, 'shop/contact.html')
