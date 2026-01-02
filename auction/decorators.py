from django.contrib.auth.decorators import login_required, user_passes_test

def staff_required(view_func):
    """Check if user is staff."""
    decorated_view_func = user_passes_test(lambda u: u.is_staff, login_url='login_user')(view_func)
    return decorated_view_func