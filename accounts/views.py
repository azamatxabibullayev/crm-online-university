from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import RedirectView, TemplateView

from .permissions import RoleRequiredMixin
from .roles import Role

ROLE_HOME = {
    Role.ADMIN: 'accounts:admin_dashboard',
    Role.INSTRUCTOR: 'accounts:instructor_dashboard',
    Role.STUDENT: 'accounts:student_dashboard',
}


class DashboardRedirectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        return reverse(ROLE_HOME[self.request.user.role])


class AdminDashboardView(RoleRequiredMixin, TemplateView):
    allowed_roles = (Role.ADMIN,)
    template_name = 'accounts/dashboard_admin.html'


class InstructorDashboardView(RoleRequiredMixin, TemplateView):
    allowed_roles = (Role.INSTRUCTOR,)
    template_name = 'accounts/dashboard_instructor.html'


class StudentDashboardView(RoleRequiredMixin, TemplateView):
    allowed_roles = (Role.STUDENT,)
    template_name = 'accounts/dashboard_student.html'
