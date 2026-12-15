from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*group_names):
    """Allow the view only to users in one of the given groups (or superusers)."""
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or user.groups.filter(name__in=group_names).exists():
                return view(request, *args, **kwargs)
            raise PermissionDenied
        return wrapper
    return decorator