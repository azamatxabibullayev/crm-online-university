from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import RedirectView, TemplateView

from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from accounts.roles import Role
from grades.selectors import current_standing, grading_progress

ROLE_HOME = {
    Role.ADMIN: 'dashboard:admin',
    Role.INSTRUCTOR: 'dashboard:instructor',
    Role.STUDENT: 'dashboard:student',
}


class HomeRedirectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        return reverse(ROLE_HOME[self.request.user.role])


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = 'dashboard/admin.html'


class InstructorDashboardView(InstructorRequiredMixin, TemplateView):
    template_name = 'dashboard/instructor.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['grading'] = grading_progress(self.request.user)
        return context


class StudentDashboardView(StudentRequiredMixin, TemplateView):
    template_name = 'dashboard/student.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['standing'] = current_standing(self.request.user)
        return context
