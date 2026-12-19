import re
from datetime import date, timedelta

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import PLATFORM_CHOICES, Order, Product, TradeIn


class BootstrapFormMixin:
    """Adds Bootstrap classes to every field so forms match the site design."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            else:
                widget.attrs.setdefault("class", "form-control")


# Accounts
class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class SignUpForm(BootstrapFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=50)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "first_name", "email"]


# Functionality 1 - Inventory
class ProductForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "title", "platform", "genre", "product_type",
            "condition", "price", "quantity", "description",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price


class ProductFilterForm(BootstrapFormMixin, forms.Form):
    """GET form used to search and filter the catalogue."""

    SORT_CHOICES = [
        ("title", "Name (A-Z)"),
        ("price", "Price (low to high)"),
        ("-price", "Price (high to low)"),
        ("-created_at", "Newest"),
    ]
    q = forms.CharField(required=False, label="Search",
                        widget=forms.TextInput(attrs={"placeholder": "Search titles..."}))
    platform = forms.ChoiceField(required=False,
                                 choices=[("", "All platforms")] + PLATFORM_CHOICES)
    condition = forms.ChoiceField(required=False,
                                  choices=[("", "Any condition")] + Product.CONDITION_CHOICES)
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES)


# Functionality 2 - Orders (checkout with simulated payment)
class CheckoutForm(BootstrapFormMixin, forms.Form):
    # Delivery details
    full_name = forms.CharField(max_length=100)
    address = forms.CharField(max_length=200)
    city = forms.CharField(max_length=50)
    phone = forms.CharField(max_length=20)
    preferred_date = forms.DateField(
        label="Preferred delivery date",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    # Simulated card payment (only the last 4 digits are saved)
    card_name = forms.CharField(max_length=100, label="Name on card")
    card_number = forms.CharField(
        max_length=19, label="Card number",
        widget=forms.TextInput(attrs={"placeholder": "1234 5678 9012 3456",
                                      "inputmode": "numeric"}),
    )
    expiry = forms.CharField(max_length=5, label="Expiry (MM/YY)",
                             widget=forms.TextInput(attrs={"placeholder": "MM/YY"}))
    cvv = forms.CharField(max_length=4, label="CVV",
                          widget=forms.PasswordInput(attrs={"inputmode": "numeric"}))

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if not re.fullmatch(r"\+?\d{8,15}", phone):
            raise forms.ValidationError("Enter a valid phone number (8-15 digits).")
        return phone

    def clean_preferred_date(self):
        chosen = self.cleaned_data["preferred_date"]
        if chosen < date.today() + timedelta(days=1):
            raise forms.ValidationError("Delivery date must be tomorrow or later.")
        return chosen

    def clean_card_number(self):
        number = self.cleaned_data["card_number"].replace(" ", "").replace("-", "")
        if not re.fullmatch(r"\d{16}", number):
            raise forms.ValidationError("Card number must be 16 digits.")
        return number

    def clean_expiry(self):
        value = self.cleaned_data["expiry"]
        match = re.fullmatch(r"(0[1-9]|1[0-2])/(\d{2})", value)
        if not match:
            raise forms.ValidationError("Use the format MM/YY.")
        month, year = int(match.group(1)), 2000 + int(match.group(2))
        today = date.today()
        if (year, month) < (today.year, today.month):
            raise forms.ValidationError("This card has expired.")
        return value

    def clean_cvv(self):
        cvv = self.cleaned_data["cvv"]
        if not re.fullmatch(r"\d{3,4}", cvv):
            raise forms.ValidationError("CVV must be 3 or 4 digits.")
        return cvv


class OrderStatusFilterForm(BootstrapFormMixin, forms.Form):
    status = forms.ChoiceField(required=False,
                               choices=[("", "All statuses")] + Order.STATUS_CHOICES)


# Functionality 3 - Trade-ins
class TradeInForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TradeIn
        fields = ["title", "platform", "condition", "notes"]
        labels = {"title": "Game title"}
        widgets = {"notes": forms.Textarea(attrs={
            "rows": 3, "placeholder": "e.g. missing case, scratches on disc"})}


class TradeInReviewForm(BootstrapFormMixin, forms.Form):
    DECISIONS = [("approve", "Approve with offer"), ("reject", "Reject")]
    decision = forms.ChoiceField(choices=DECISIONS, widget=forms.RadioSelect)
    offer_value = forms.DecimalField(max_digits=8, decimal_places=2, required=False,
                                     label="Offer value")
    staff_comment = forms.CharField(max_length=255, required=False,
                                    label="Comment / reason")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["decision"].widget.attrs["class"] = "form-check-input"

    def clean(self):
        cleaned = super().clean()
        decision = cleaned.get("decision")
        offer = cleaned.get("offer_value")
        if decision == "approve" and (offer is None or offer <= 0):
            self.add_error("offer_value", "Enter an offer greater than zero to approve.")
        if decision == "reject" and not cleaned.get("staff_comment"):
            self.add_error("staff_comment", "Give a reason when rejecting a request.")
        return cleaned


class TradeInStatusFilterForm(BootstrapFormMixin, forms.Form):
    status = forms.ChoiceField(required=False,
                               choices=[("", "All statuses")] + TradeIn.STATUS_CHOICES)