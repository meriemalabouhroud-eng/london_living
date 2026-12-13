from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied


def has_role(user, *roles):
    return user.is_superuser or user.groups.filter(name__in=roles).exists()


def role_required(*roles):
    def check(user):
        if has_role(user, *roles):
            return True
        raise PermissionDenied
    return user_passes_test(check)