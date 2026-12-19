from django import template
from django.utils.text import slugify

register = template.Library()

STATUS_COLOURS = {
    # orders
    "Pending": "warning", "Shipped": "info", "Delivered": "success", "Cancelled": "secondary",
    # trade-ins
    "Submitted": "warning", "Approved": "primary", "Rejected": "danger", "Completed": "success",
}


@register.filter
def status_colour(status):
    """Bootstrap colour name for an order or trade-in status badge."""
    return STATUS_COLOURS.get(status, "secondary")


@register.filter
def platform_class(platform):
    """CSS class used to colour product cards by platform, e.g. 'plat-ps5'."""
    return "plat-" + slugify(platform)