from django.contrib.auth import views as auth_views
from django.urls import path, register_converter

from . import staff_views, views
from .converters import ObjectIdConverter
from .forms import LoginForm

# <oid:pk> only matches valid MongoDB ObjectIds (24 hex characters)
register_converter(ObjectIdConverter, "oid")

urlpatterns = [
    # Home and accounts
    path("", views.home, name="home"),
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/login/", auth_views.LoginView.as_view(authentication_form=LoginForm), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),

    # Functionality 1 - catalogue (customers)
    path("products/", views.product_list, name="product_list"),
    path("products/<oid:pk>/", views.product_detail, name="product_detail"),

    # Functionality 2 - cart, checkout and orders (customers)
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<oid:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<oid:pk>/", views.cart_update, name="cart_update"),
    path("cart/remove/<oid:pk>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.my_orders, name="my_orders"),
    path("orders/<oid:pk>/", views.order_detail, name="order_detail"),
    path("orders/<oid:pk>/cancel/", views.order_cancel, name="order_cancel"),

    # Functionality 3 - trade-ins (customers)
    path("tradeins/", views.my_tradeins, name="my_tradeins"),
    path("tradeins/new/", views.tradein_create, name="tradein_create"),

    # Staff area
    path("staff/", staff_views.dashboard, name="staff_dashboard"),
    path("staff/products/", staff_views.product_list, name="staff_products"),
    path("staff/products/new/", staff_views.product_create, name="staff_product_create"),
    path("staff/products/<oid:pk>/edit/", staff_views.product_edit, name="staff_product_edit"),
    path("staff/products/<oid:pk>/delete/", staff_views.product_delete, name="staff_product_delete"),
    path("staff/orders/", staff_views.order_list, name="staff_orders"),
    path("staff/orders/<oid:pk>/status/", staff_views.order_update_status, name="staff_order_status"),
    path("staff/tradeins/", staff_views.tradein_list, name="staff_tradeins"),
    path("staff/tradeins/<oid:pk>/", staff_views.tradein_review, name="staff_tradein_review"),
    path("staff/tradeins/<oid:pk>/complete/", staff_views.tradein_complete, name="staff_tradein_complete"),
]