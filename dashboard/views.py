from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import RedirectView, TemplateView

from academics.models import CourseOffering, Term
from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from accounts.roles import Role
from analytics.selectors import stats_for
from attendance.selectors import Tally
from grades.selectors import current_standing, grading_progress
from schedule.selectors import slots_today
from studentrequests.models import StudentRequest
from studentrequests.selectors import requests_of, reviewable_by

ROLE_HOME = {
    Role.ADMIN: 'dashboard:admin',
    Role.INSTRUCTOR: 'dashboard:instructor',
    Role.STUDENT: 'dashboard:student',
}


class HomeRedirectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        return reverse(ROLE_HOME[self.request.user.role])


def pending_for_review(user):
    pending = reviewable_by(user).filter(status=StudentRequest.Status.PENDING)
    return pending.count(), list(pending[:5])


def term_health():
    term = Term.current()
    if term is None:
        return {'term': None}
    stats = stats_for(CourseOffering.objects.filter(term=term).select_related('course', 'term', 'instructor__user'))
    total = Tally()
    for item in stats:
        for row in item.rows:
            total = total + row.tally
    return {'term': term, 'attendance_rate': total.rate, 'at_risk_count': sum(len(item.at_risk) for item in stats)}


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = 'dashboard/admin.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pending_count'], context['pending_requests'] = pending_for_review(self.request.user)
        context['today_slots'] = slots_today(self.request.user)
        context.update(term_health())
        return context


class InstructorDashboardView(InstructorRequiredMixin, TemplateView):
    template_name = 'dashboard/instructor.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['grading'] = grading_progress(self.request.user)
        context['today_slots'] = slots_today(self.request.user)
        context['pending_count'], context['pending_requests'] = pending_for_review(self.request.user)
        return context


class StudentDashboardView(StudentRequiredMixin, TemplateView):
    template_name = 'dashboard/student.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['standing'] = current_standing(self.request.user)
        context['today_slots'] = slots_today(self.request.user)
        context['open_requests'] = list(
            requests_of(self.request.user.student_profile).filter(status=StudentRequest.Status.PENDING)[:5]
        )
        return context
