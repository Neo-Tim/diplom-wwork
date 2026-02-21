"""
Контекст-процессоры для шаблонов.
"""

from .utils import get_cart_items, get_cart_total, get_cart_count


def cart_context(request):
    """
    Добавляет в контекст данные корзины:
    cart_items, cart_total, cart_count.
    """
    return {
        'cart_items': get_cart_items(request),
        'cart_total': get_cart_total(request),
        'cart_count': get_cart_count(request),
    }
