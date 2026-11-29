from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.functional import cached_property
from django.views.generic import CreateView, FormView, ListView, TemplateView, UpdateView

from academics.models import CourseOffering, Enrollment, Term
from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from core.views import PageContextMixin, SafeDeleteView, SearchListView

from .forms import AttendanceForm, SessionForm
from .models import AttendanceRecord, ClassSession
from .selectors import combined, tallies


class OwnOfferingMixin(InstructorRequiredMixin):
    @cached_property
    def offering(self):
        return get_object_or_404(
            CourseOffering.objects.select_related('course', 'term'),
            pk=self.kwargs['offering_pk'],
            instructor__user=self.request.user,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offering'] = self.offering
        return context


class OwnSessionMixin(InstructorRequiredMixin):
    def get_queryset(self):
        return ClassSession.objects.filter(
            offering__instructor__user=self.request.user,
        ).select_related('offering__course', 'offering__term')

    @cached_property
    def session(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs['pk'])

    def get_session_list_url(self, offering):
        return reverse('attendance:session_list', kwargs={'offering_pk': offering.pk})


class SessionListView(OwnOfferingMixin, ListView):
    template_name = 'attendance/session_list.html'
    paginate_by = 20

    def get_queryset(self):
        return ClassSession.objects.filter(offering=self.offering).annotate(marked=Count('records'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['enrolled'] = self.offering.enrollments.count()
        return context


class SessionCreateView(OwnOfferingMixin, PageContextMixin, SuccessMessageMixin, CreateView):
    form_class = SessionForm
    template_name = 'crud/form.html'
    page_title = 'New class session'
    submit_label = 'Create and take attendance'
    success_message = 'Session created. Mark attendance below.'

    def get_cancel_url(self):
        return reverse('attendance:session_list', kwargs={'offering_pk': self.offering.pk})

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['offering'] = self.offering
        return kwargs

    def form_valid(self, form):
        form.instance.offering = self.offering
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('attendance:session_mark', kwargs={'pk': self.object.pk})


class SessionUpdateView(OwnSessionMixin, PageContextMixin, SuccessMessageMixin, UpdateView):
    form_class = SessionForm
    template_name = 'crud/form.html'
    page_title = 'Edit class session'
    success_message = 'Session saved.'

    def get_cancel_url(self):
        return self.get_session_list_url(self.object.offering)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['offering'] = self.object.offering
        return kwargs

    def get_success_url(self):
        return self.get_session_list_url(self.object.offering)


class SessionMarkView(OwnSessionMixin, FormView):
    template_name = 'attendance/session_mark.html'

    def get_form(self, form_class=None):
        enrollments = self.session.offering.enrollments.select_related('student__user')
        return AttendanceForm(self.session, enrollments, **self.get_form_kwargs())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['session'] = self.session
        context['offering'] = self.session.offering
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Attendance saved.')
        return redirect(self.get_session_list_url(self.session.offering))

    def form_invalid(self, form):
        messages.error(self.request, 'Choose a status for every student.')
        return super().form_invalid(form)


class SessionDeleteView(OwnSessionMixin, SafeDeleteView):
    page_title = 'Delete class session'
    success_message = 'Session deleted.'
    warning = 'The attendance records of this session will be deleted too.'

    def get_success_url(self):
        return self.get_session_list_url(self.object.offering)


class StudentAttendanceView(StudentRequiredMixin, TemplateView):
    template_name = 'attendance/student_summary.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.request.user.student_profile
        enrollments = Enrollment.objects.filter(student=student).select_related(
            'offering__course', 'offering__term',
        ).order_by('-offering__term__start_date', 'offering__course__code')
        by_offering = tallies(student_ids=[student.pk])
        context['rows'] = [
            (enrollment.offering, by_offering.get((enrollment.offering_id, student.pk))) for enrollment in enrollments
        ]
        context['overall'] = combined(by_offering)
        return context


class StudentAttendanceDetailView(StudentRequiredMixin, ListView):
    template_name = 'attendance/student_detail.html'
    paginate_by = 30

    @cached_property
    def enrollment(self):
        return get_object_or_404(
            Enrollment.objects.select_related('offering__course', 'offering__term'),
            offering_id=self.kwargs['offering_pk'],
            student__user=self.request.user,
        )

    def get_queryset(self):
        return ClassSession.objects.filter(offering_id=self.enrollment.offering_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        statuses = dict(
            AttendanceRecord.objects.filter(
                enrollment=self.enrollment, session__in=context['object_list'],
            ).values_list('session_id', 'status')
        )
        labels = dict(AttendanceRecord.Status.choices)
        context['offering'] = self.enrollment.offering
        context['rows'] = [
            (session, statuses.get(session.pk), labels.get(statuses.get(session.pk)))
            for session in context['object_list']
        ]
        context['tally'] = tallies(
            offering_ids=[self.enrollment.offering_id], student_ids=[self.enrollment.student_id],
        ).get((self.enrollment.offering_id, self.enrollment.student_id))
        return context


class AttendanceReviewView(AdminRequiredMixin, SearchListView):
    template_name = 'attendance/review.html'
    paginate_by = 30
    queryset = AttendanceRecord.objects.select_related(
        'session__offering__course', 'session__offering__term', 'enrollment__student__user',
    ).order_by('-session__date', 'enrollment__student__user__last_name')
    search_fields = (
        'enrollment__student__user__first_name',
        'enrollment__student__user__last_name',
        'enrollment__student__student_number',
        'session__offering__course__code',
    )
    filter_params = {
        'offering': 'session__offering_id',
        'term': 'session__offering__term_id',
        'status': 'status',
        'date_from': 'session__date__gte',
        'date_to': 'session__date__lte',
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offerings'] = CourseOffering.objects.select_related('course', 'term')
        context['terms'] = Term.objects.all()
        context['statuses'] = AttendanceRecord.Status.choices
        return context
