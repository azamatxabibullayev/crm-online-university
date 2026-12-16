from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import RedirectView, TemplateView

from academics.models import CourseOffering, InstructorProfile, StudentProfile, Term
from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from accounts.roles import Role
from analytics.selectors import stats_for, student_rows
from attendance.selectors import Tally
from grades.selectors import grading_progress
from notifications.models import Notification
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


LETTERS = ('A', 'B', 'C', 'D', 'F')


def overall_rate(stats):
    total = Tally()
    for item in stats:
        for row in item.rows:
            total = total + row.tally
    return total.rate


def term_health():
    term = Term.current()
    if term is None:
        return {'term': None}
    offerings = CourseOffering.objects.filter(term=term).select_related('course', 'term', 'instructor__user')
    stats = stats_for(offerings)
    distribution = {letter: 0 for letter in LETTERS}
    risky = {}
    for item in stats:
        for letter, count in item.distribution.items():
            distribution[letter] += count
        for row in item.at_risk:
            entry = risky.setdefault(row.enrollment.student_id, {'student': row.enrollment.student, 'courses': [], 'rates': [], 'letters': []})
            entry['courses'].append(item.offering.course.code)
            if row.tally.rate is not None:
                entry['rates'].append(row.tally.rate)
            if row.letter:
                entry['letters'].append(row.letter)
    at_risk = []
    for entry in risky.values():
        at_risk.append({
            'student': entry['student'],
            'courses': ', '.join(sorted(set(entry['courses']))),
            'rate': min(entry['rates']) if entry['rates'] else None,
            'letter': max(entry['letters'], key=LETTERS.index) if entry['letters'] else None,
        })
    at_risk.sort(key=lambda entry: (entry['rate'] is None, entry['rate'] or 0))
    peak = max(distribution.values(), default=0)
    return {
        'term': term,
        'offering_count': len(stats),
        'attendance_rate': overall_rate(stats),
        'at_risk_count': len(risky),
        'at_risk_rows': at_risk[:6],
        'distribution': [
            (letter, count, round(100 * count / peak) if peak else 0) for letter, count in distribution.items()
        ],
    }


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = 'dashboard/admin.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pending_count'], context['pending_requests'] = pending_for_review(self.request.user)
        context['today_slots'] = slots_today(self.request.user)
        context['student_count'] = StudentProfile.objects.count()
        context['instructor_count'] = InstructorProfile.objects.count()
        context.update(term_health())
        return context


class InstructorDashboardView(InstructorRequiredMixin, TemplateView):
    template_name = 'dashboard/instructor.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        grading = grading_progress(self.request.user)
        stats = {item.offering.pk: item for item in stats_for([offering for offering, _, _ in grading])}
        cards = [
            {'offering': offering, 'components': components, 'missing': missing, 'stats': stats[offering.pk]}
            for offering, components, missing in grading
        ]
        context['cards'] = cards
        context['student_count'] = len({row.enrollment.student_id for item in stats.values() for row in item.rows})
        context['missing_total'] = sum(card['missing'] for card in cards)
        context['today_slots'] = slots_today(self.request.user)
        context['pending_count'], context['pending_requests'] = pending_for_review(self.request.user)
        return context


class StudentDashboardView(StudentRequiredMixin, TemplateView):
    template_name = 'dashboard/student.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        term = Term.current()
        rows = [row for row in student_rows(user.student_profile) if term and row.enrollment.offering.term_id == term.pk]
        total = Tally()
        for row in rows:
            total = total + row.tally
        percents = [row.percent for row in rows if row.percent is not None]
        pending = requests_of(user.student_profile).filter(status=StudentRequest.Status.PENDING)
        context['rows'] = rows
        context['attendance_rate'] = total.rate
        context['average_percent'] = round(sum(percents) / len(percents), 1) if percents else None
        context['pending_total'] = pending.count()
        context['open_requests'] = list(pending[:5])
        context['recent_notifications'] = list(Notification.objects.filter(recipient=user)[:4])
        context['today_slots'] = slots_today(user)
        return context
