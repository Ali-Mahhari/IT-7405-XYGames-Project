"""
Staff-only views: dashboard, inventory management, order processing and trade-in review 
Every view is protected by @staff_required.
"""
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import staff_required
from .forms import (
    OrderStatusFilterForm,
    ProductForm,
    TradeInReviewForm,
    TradeInStatusFilterForm,
)
from .models import Order, Product, TradeIn
from .views import restore_stock


@staff_required
def dashboard(request):
    context = {
        "low_stock": Product.objects.filter(quantity__lt=Product.LOW_STOCK_LEVEL).count(),
        "pending_orders": Order.objects.filter(status="Pending").count(),
        "new_tradeins": TradeIn.objects.filter(status="Submitted").count(),
        "product_count": Product.objects.count(),
        "recent_orders": Order.objects.all()[:5],
    }
    return render(request, "staff/dashboard.html", context)


# Functionality 1 - Inventory management
@staff_required
def product_list(request):
    products = Product.objects.all()
    q = request.GET.get("q", "").strip()
    stock = request.GET.get("stock", "")
    if q:
        products = products.filter(title__icontains=q)
    if stock == "low":
        products = products.filter(quantity__gt=0, quantity__lt=Product.LOW_STOCK_LEVEL)
    elif stock == "out":
        products = products.filter(quantity=0)
    return render(request, "staff/product_list.html",
                  {"products": products, "q": q, "stock": stock})


@staff_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"{product.title} was added to the inventory.")
        return redirect("staff_products")
    return render(request, "staff/product_form.html", {"form": form, "title": "Add product"})


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{product.title} was updated.")
        return redirect("staff_products")
    return render(request, "staff/product_form.html",
                  {"form": form, "title": f"Edit {product.title}", "product": product})


@staff_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        title = product.title
        product.delete()
        messages.success(request, f"{title} was removed from the inventory.")
        return redirect("staff_products")
    return render(request, "staff/product_confirm_delete.html", {"product": product})


# Functionality 2 - Order processing
@staff_required
def order_list(request):
    form = OrderStatusFilterForm(request.GET or None)
    orders = Order.objects.select_related("user")
    if form.is_valid() and form.cleaned_data["status"]:
        orders = orders.filter(status=form.cleaned_data["status"])
    return render(request, "staff/order_list.html", {"orders": orders, "form": form})


@staff_required
@require_POST
def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("status")
    if new_status not in Order.NEXT_STATUSES[order.status]:
        messages.error(request, f"An order that is {order.get_status_display()} cannot be moved to that status.")
        return redirect("order_detail", pk=order.pk)

    order.status = new_status
    if new_status == "Cancelled":
        order.payment.status = "Refunded"
        restore_stock(order)
    order.save()
    messages.success(request, f"Order updated to '{order.get_status_display()}'.")
    return redirect("order_detail", pk=order.pk)


# Functionality 3 - Trade-in review
@staff_required
def tradein_list(request):
    form = TradeInStatusFilterForm(request.GET or None)
    tradeins = TradeIn.objects.select_related("user")
    if form.is_valid() and form.cleaned_data["status"]:
        tradeins = tradeins.filter(status=form.cleaned_data["status"])
    return render(request, "staff/tradein_list.html", {"tradeins": tradeins, "form": form})


@staff_required
def tradein_review(request, pk):
    tradein = get_object_or_404(TradeIn, pk=pk)
    form = None
    if tradein.status == "Submitted":
        form = TradeInReviewForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            data = form.cleaned_data
            tradein.staff_comment = data["staff_comment"]
            tradein.reviewed_at = timezone.now()
            if data["decision"] == "approve":
                tradein.status = "Approved"
                tradein.offer_value = data["offer_value"]
                messages.success(request, "Trade-in approved and offer sent to the customer.")
            else:
                tradein.status = "Rejected"
                messages.info(request, "Trade-in rejected.")
            tradein.save()
            return redirect("staff_tradein_review", pk=tradein.pk)
    return render(request, "staff/tradein_review.html", {"tradein": tradein, "form": form})


@staff_required
@require_POST
def tradein_complete(request, pk):
    """Customer brought the item in and accepted the offer: add it to stock."""
    tradein = get_object_or_404(TradeIn, pk=pk)
    if tradein.status != "Approved":
        messages.error(request, "Only approved trade-ins can be completed.")
        return redirect("staff_tradein_review", pk=tradein.pk)

    tradein.status = "Completed"
    tradein.save()

    product = Product.objects.filter(
        title__iexact=tradein.title, platform=tradein.platform, condition="Pre-owned"
    ).first()
    if product:
        product.quantity += 1
        product.save(update_fields=["quantity"])
        messages.success(request, f"Trade-in completed. {product.title} stock increased to {product.quantity}.")
    else:
        resale_price = (tradein.offer_value * TradeIn.RESALE_MARKUP).quantize(Decimal("0.01"))
        product = Product.objects.create(
            title=tradein.title,
            platform=tradein.platform,
            genre="Other",
            product_type="Game",
            condition="Pre-owned",
            price=resale_price,
            quantity=1,
            description=f"Pre-owned copy from a trade-in ({tradein.condition}).",
        )
        messages.success(request, f"Trade-in completed. {product.title} was added to the inventory "
                                  f"at {resale_price} - please check the genre and price.")
    return redirect("staff_product_edit", pk=product.pk)