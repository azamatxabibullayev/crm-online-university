from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from .roles import Role


class RoleRequiredMixin(UserPassesTestMixin):
    allowed_roles = ()

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and user.role in self.allowed_roles


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.ADMIN,)


class InstructorRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.INSTRUCTOR,)

    def test_func(self):
        return super().test_func() and hasattr(self.request.user, 'instructor_profile')


class StudentRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.STUDENT,)

    def test_func(self):
        return super().test_func() and hasattr(self.request.user, 'student_profile')


class AdminOrInstructorRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.ADMIN, Role.INSTRUCTOR)

    def test_func(self):
        user = self.request.user
        if not super().test_func():
            return False
        return user.role == Role.ADMIN or hasattr(user, 'instructor_profile')


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
