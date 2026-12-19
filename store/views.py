"""
Customer-facing views: catalogue, cart/checkout, orders and trade-ins.
Staff views are in staff_views.py.
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import cart
from .forms import CheckoutForm, ProductFilterForm, SignUpForm, TradeInForm
from .models import PLATFORM_CHOICES, Delivery, Order, OrderItem, Payment, Product, TradeIn


# Shared helper
def restore_stock(order):
    """Put the items of a cancelled order back into stock."""
    for item in order.items:
        product = Product.objects.filter(pk=item.product_id).first()
        if product:  # the product may have been deleted since the order was placed
            product.quantity += item.quantity
            product.save(update_fields=["quantity"])


# Home and accounts
def home(request):
    latest = Product.objects.filter(quantity__gt=0).order_by("-created_at")[:8]
    platforms = [value for value, _ in PLATFORM_CHOICES]
    return render(request, "store/home.html", {"latest": latest, "platforms": platforms})


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to XY Games, {user.first_name}! Your account is ready.")
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


# Functionality 1 - Catalogue (browse, search and filter)
def product_list(request):
    form = ProductFilterForm(request.GET or None)
    products = Product.objects.all()
    if form.is_valid():
        data = form.cleaned_data
        if data["q"]:
            products = products.filter(title__icontains=data["q"])
        if data["platform"]:
            products = products.filter(platform=data["platform"])
        if data["condition"]:
            products = products.filter(condition=data["condition"])
        if data["sort"]:
            products = products.order_by(data["sort"])
    return render(request, "store/product_list.html", {"form": form, "products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})


# Functionality 2 - Cart, checkout and orders
@login_required
@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        qty = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        qty = 1
    in_cart = cart.get_cart(request).get(str(product.pk), 0)
    if not product.in_stock:
        messages.error(request, f"Sorry, {product.title} is out of stock.")
    elif in_cart + qty > product.quantity:
        messages.warning(request, f"Only {product.quantity} of {product.title} available.")
        cart.set_quantity(request, product.pk, product.quantity)
    else:
        cart.set_quantity(request, product.pk, in_cart + qty)
        messages.success(request, f"Added {product.title} to your cart.")
    return redirect(request.POST.get("next") or "cart")


@login_required
def cart_view(request):
    lines, total = cart.get_lines(request)
    return render(request, "store/cart.html", {"lines": lines, "total": total})


@login_required
@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get("quantity", 0))
    except ValueError:
        qty = 0
    if qty > product.quantity:
        qty = product.quantity
        messages.warning(request, f"Only {product.quantity} of {product.title} available.")
    cart.set_quantity(request, product.pk, qty)
    return redirect("cart")


@login_required
@require_POST
def cart_remove(request, pk):
    cart.set_quantity(request, pk, 0)
    messages.info(request, "Item removed from your cart.")
    return redirect("cart")


@login_required
def checkout(request):
    lines, total = cart.get_lines(request)
    if not lines:
        messages.info(request, "Your cart is empty.")
        return redirect("product_list")

    form = CheckoutForm(request.POST or None,
                        initial={"full_name": request.user.get_full_name()})
    if request.method == "POST" and form.is_valid():
        # 1. Check availability again (stock may have changed since adding to cart)
        short = [line for line in lines if line["quantity"] > line["product"].quantity]
        if short:
            names = ", ".join(line["product"].title for line in short)
            messages.error(request, f"Not enough stock for: {names}. Please update your cart.")
            return redirect("cart")

        # 2. Build the order document with embedded items, delivery and payment
        data = form.cleaned_data
        items = [
            OrderItem(
                product_id=line["product"].pk,
                title=line["product"].title,
                platform=line["product"].platform,
                unit_price=line["product"].price,
                quantity=line["quantity"],
            )
            for line in lines
        ]
        order = Order.objects.create(
            user=request.user,
            items=items,
            total=total,
            delivery=Delivery(
                full_name=data["full_name"], address=data["address"], city=data["city"],
                phone=data["phone"], preferred_date=data["preferred_date"],
            ),
            payment=Payment(  # simulated payment (only the last 4 digits are kept)
                status="Paid", method="Card",
                card_last4=data["card_number"][-4:], paid_at=timezone.now(),
            ),
        )

        # 3. Deduct the ordered quantities from stock
        for line in lines:
            product = line["product"]
            product.quantity -= line["quantity"]
            product.save(update_fields=["quantity"])

        cart.clear(request)
        messages.success(request, "Payment accepted. Your order has been placed!")
        return redirect("order_detail", pk=order.pk)

    return render(request, "store/checkout.html", {"form": form, "lines": lines, "total": total})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "store/my_orders.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    # Customers can only open their own orders; staff can open any order
    if request.user.is_staff:
        order = get_object_or_404(Order, pk=pk)
    else:
        order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if not order.can_cancel:
        messages.error(request, "Only pending orders can be cancelled.")
    else:
        order.status = "Cancelled"
        order.payment.status = "Refunded"
        order.save()
        restore_stock(order)
        messages.success(request, "Your order was cancelled and the payment refunded.")
    return redirect("order_detail", pk=order.pk)


# Functionality 3 - Trade-ins (customer side)
@login_required
def my_tradeins(request):
    tradeins = TradeIn.objects.filter(user=request.user)
    return render(request, "store/my_tradeins.html", {"tradeins": tradeins})


@login_required
def tradein_create(request):
    form = TradeInForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        tradein = form.save(commit=False)
        tradein.user = request.user
        tradein.save()
        messages.success(request, "Trade-in request submitted. Our staff will review it shortly.")
        return redirect("my_tradeins")
    return render(request, "store/tradein_form.html", {"form": form})