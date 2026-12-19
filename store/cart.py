"""
Shopping cart stored in the user's session (not in MongoDB).
The session holds {product_id: quantity}; product details are always read from the products collection so prices and stock are up to date.
"""
from decimal import Decimal

from .models import Product

SESSION_KEY = "cart"


def get_cart(request):
    return request.session.get(SESSION_KEY, {})


def save_cart(request, cart):
    request.session[SESSION_KEY] = cart
    request.session.modified = True


def set_quantity(request, product_id, quantity):
    cart = get_cart(request)
    if quantity > 0:
        cart[str(product_id)] = quantity
    else:
        cart.pop(str(product_id), None)
    save_cart(request, cart)


def clear(request):
    save_cart(request, {})


def count(request):
    return sum(get_cart(request).values())


def get_lines(request):
    """Return (lines, total) where each line has the product, quantity and line total."""
    cart = get_cart(request)
    products = Product.objects.filter(pk__in=list(cart.keys()))
    lines, total = [], Decimal("0.00")
    for product in products:
        qty = cart[str(product.pk)]
        line_total = product.price * qty
        total += line_total
        lines.append({"product": product, "quantity": qty, "line_total": line_total})
    return lines, total