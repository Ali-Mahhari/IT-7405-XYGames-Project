from django.contrib import admin

from .models import Order, Product, TradeIn


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "platform", "condition", "product_type", "price", "quantity")
    list_filter = ("platform", "condition", "product_type")
    search_fields = ("title", "genre")
    list_editable = ("price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("pk", "user", "status", "total", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username",)
    # Embedded documents are shown read-only; status is the only field staff change here
    readonly_fields = ("user", "items", "total", "delivery", "payment", "created_at")
    fields = ("user", "status", "total", "items", "delivery", "payment", "created_at")


@admin.register(TradeIn)
class TradeInAdmin(admin.ModelAdmin):
    list_display = ("title", "platform", "condition", "user", "status", "offer_value", "submitted_at")
    list_filter = ("status", "platform", "condition")
    search_fields = ("title", "user__username")