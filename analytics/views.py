from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView

from academics.models import Term
from accounts.permissions import AdminOrInstructorRequiredMixin
from accounts.roles import Role
from attendance.selectors import Tally

from .selectors import ATTENDANCE_RISK_BELOW, offerings_in_scope, stats_for, student_rows


class OverviewView(LoginRequiredMixin, TemplateView):
    def get_template_names(self):
        if self.request.user.role == Role.STUDENT:
            return ['analytics/student.html']
        return ['analytics/overview.html']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['risk_threshold'] = ATTENDANCE_RISK_BELOW
        if user.role == Role.STUDENT:
            return self.add_student(context, user)
        return self.add_staff(context, user)

    def add_student(self, context, user):
        rows = student_rows(user.student_profile)
        total = Tally()
        for row in rows:
            total = total + row.tally
        context['rows'] = rows
        context['overall'] = total
        return context

    def add_staff(self, context, user):
        terms = Term.objects.all()
        selected = self.request.GET.get('term', '')
        if 'term' not in self.request.GET:
            current = Term.current()
            selected = str(current.pk) if current else ''
        offerings = offerings_in_scope(user)
        if selected.isdigit():
            offerings = offerings.filter(term_id=selected)
        stats = stats_for(offerings.order_by('-term__start_date', 'course__code', 'group_name'))
        total = Tally()
        percents = []
        risky = set()
        for item in stats:
            risky.update(row.enrollment.student_id for row in item.at_risk)
            percents.extend(row.percent for row in item.rows if row.percent is not None)
            for row in item.rows:
                total = total + row.tally
        context['stats'] = stats
        context['summary'] = {
            'offerings': len(stats),
            'students': sum(len(item.rows) for item in stats),
            'attendance': total.rate,
            'average': round(sum(percents) / len(percents), 1) if percents else None,
            'at_risk': len(risky),
        }
        context['terms'] = terms
        context['selected_term'] = selected
        return context


class OfferingAnalyticsView(AdminOrInstructorRequiredMixin, TemplateView):
    template_name = 'analytics/offering.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        offering = get_object_or_404(offerings_in_scope(self.request.user), pk=self.kwargs['pk'])
        stats = stats_for([offering])[0]
        context['offering'] = offering
        context['stats'] = stats
        context['risk_threshold'] = ATTENDANCE_RISK_BELOW
        context['distribution'] = list(stats.distribution.items())
        context['peak'] = max(stats.distribution.values(), default=0) or 1
        return context
