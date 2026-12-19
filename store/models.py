from decimal import Decimal

from django.conf import settings
from django.db import models
from django_mongodb_backend.fields import (
    EmbeddedModelArrayField,
    EmbeddedModelField,
    ObjectIdField,
)
from django_mongodb_backend.models import EmbeddedModel

# Shared choices
PLATFORM_CHOICES = [
    ("PS5", "PS5"),
    ("PS4", "PS4"),
    ("Xbox Series X|S", "Xbox Series X|S"),
    ("Xbox One", "Xbox One"),
    ("Nintendo Switch", "Nintendo Switch"),
    ("PC", "PC"),
]


# Functionality 1 - Inventory: collection "products"
class Product(models.Model):
    TYPE_CHOICES = [("Game", "Game"), ("Console", "Console"), ("Accessory", "Accessory")]
    CONDITION_CHOICES = [("New", "New"), ("Pre-owned", "Pre-owned")]
    LOW_STOCK_LEVEL = 3

    title = models.CharField(max_length=150)
    platform = models.CharField(max_length=30, choices=PLATFORM_CHOICES)
    genre = models.CharField(max_length=50)
    product_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="Game")
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default="New")
    price = models.DecimalField(max_digits=8, decimal_places=2)  # stored as Decimal128
    quantity = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "products"
        ordering = ["title"]
        # Same compound index as in Task 2 (catalogue filtered by platform, sorted by price)
        indexes = [models.Index(fields=["platform", "price"], name="platform_price")]

    def __str__(self):
        return f"{self.title} ({self.platform}, {self.condition})"

    @property
    def in_stock(self):
        return self.quantity > 0

    @property
    def is_low_stock(self):
        return 0 < self.quantity < self.LOW_STOCK_LEVEL


# Functionality 2 - Orders: collection "orders"
# OrderItem, Delivery and Payment are EMBEDDED inside each order document.
# The customer is REFERENCED through user_id.
class OrderItem(EmbeddedModel):
    product_id = ObjectIdField()  # reference to products._id
    title = models.CharField(max_length=150)  # copied at checkout
    platform = models.CharField(max_length=30)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)  # price paid
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} x {self.title}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class Delivery(EmbeddedModel):
    full_name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    phone = models.CharField(max_length=20)
    preferred_date = models.DateField()

    def __str__(self):
        return f"{self.full_name}, {self.address}, {self.city}"


class Payment(EmbeddedModel):
    status = models.CharField(max_length=20, default="Paid")
    method = models.CharField(max_length=20, default="Card")
    card_last4 = models.CharField(max_length=4)  # full card number is never stored
    paid_at = models.DateTimeField()

    def __str__(self):
        return f"{self.status} ({self.method} ending {self.card_last4})"


class Order(models.Model):
    # Stored values match the Task 2 data.
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Shipped", "Sent for Delivery"),
        ("Delivered", "Received"),
        ("Cancelled", "Cancelled"),
    ]
    # Which status each status may move to next (used by staff and customer views)
    NEXT_STATUSES = {
        "Pending": ["Shipped", "Cancelled"],
        "Shipped": ["Delivered"],
        "Delivered": [],
        "Cancelled": [],
    }

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )  # stored as user_id (ObjectId)
    items = EmbeddedModelArrayField(OrderItem)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    delivery = EmbeddedModelField(Delivery)
    payment = EmbeddedModelField(Payment)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "orders"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order {self.pk} - {self.user.username} - {self.status}"

    @property
    def can_cancel(self):
        return self.status == "Pending"

    def next_status_choices(self):
        labels = dict(self.STATUS_CHOICES)
        return [(s, labels[s]) for s in self.NEXT_STATUSES[self.status]]


# Functionality 3 - Trade-ins: collection "tradeins"
# The customer is REFERENCED through user_id.
class TradeIn(models.Model):
    CONDITION_CHOICES = [
        ("Like New", "Like New"),
        ("Good", "Good"),
        ("Fair", "Fair"),
        ("Poor", "Poor"),
    ]
    STATUS_CHOICES = [
        ("Submitted", "Submitted"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
        ("Completed", "Completed"),
    ]
    RESALE_MARKUP = Decimal("1.75")  # resale price = offer x 1.75

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tradeins"
    )
    title = models.CharField(max_length=150)
    platform = models.CharField(max_length=30, choices=PLATFORM_CHOICES)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Submitted")
    offer_value = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    staff_comment = models.CharField(max_length=255, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "tradeins"
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.title} ({self.platform}) - {self.status}"