"""
Вспомогательные функции для работы с корзиной.
"""

from decimal import Decimal

from .models import CartItem


def get_cart_queryset(request):
    """
    Возвращает QuerySet элементов корзины для текущего пользователя/сессии.
    """
    if request.user.is_authenticated:
        return CartItem.objects.filter(user=request.user).select_related('product')
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    return CartItem.objects.filter(session_key=session_key).select_related('product')


def get_cart_items(request):
    """Список элементов корзины."""
    return list(get_cart_queryset(request))


def get_cart_total(request):
    """Общая сумма корзины."""
    items = get_cart_queryset(request)
    total = sum(item.total_price for item in items)
    return total if total else Decimal('0')


def get_cart_count(request):
    """Количество товаров в корзине."""
    items = get_cart_queryset(request)
    return sum(item.quantity for item in items)


def add_to_cart(request, product, quantity=1):
    """
    Добавляет товар в корзину или увеличивает количество.
    Возвращает (cart_item, created).
    """
    if request.user.is_authenticated:
        item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity},
        )
    else:
        if not request.session.session_key:
            request.session.create()
        item, created = CartItem.objects.get_or_create(
            session_key=request.session.session_key,
            product=product,
            defaults={'quantity': quantity},
        )
    if not created:
        item.quantity += quantity
        item.save()
    return item, created
