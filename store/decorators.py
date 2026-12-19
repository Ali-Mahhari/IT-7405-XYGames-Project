from django.contrib.auth.decorators import user_passes_test


def staff_required(view_func):
    """Only staff users may open the view; others are sent to the login page."""
    return user_passes_test(lambda u: u.is_active and u.is_staff)(view_func)