from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import RedirectView, TemplateView, UpdateView

from .forms import ProfileForm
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


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'


class ProfileEditView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = ProfileForm
    template_name = 'accounts/profile_form.html'
    success_url = reverse_lazy('accounts:profile')
    success_message = 'Your profile has been updated.'

    def get_object(self, queryset=None):
        return self.request.user


class PasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    template_name = 'accounts/security/change.html'
    success_url = reverse_lazy('accounts:profile')
    success_message = 'Your password has been changed.'
