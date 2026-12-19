from django.conf import settings

from . import cart


def cart_count(request):
    """Makes the cart item count and currency symbol available in every template."""
    return {
        "cart_count": cart.count(request),
        "currency": settings.CURRENCY_SYMBOL,
    }