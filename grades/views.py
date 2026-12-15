from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.functional import cached_property
from django.views.generic import CreateView, FormView, TemplateView, UpdateView

from academics.models import CourseOffering, Enrollment, Term
from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from attendance.views import OwnOfferingMixin
from core.views import PageContextMixin, SafeDeleteView, SearchListView

from .forms import AssessmentForm, ScoreFormSet
from .models import Assessment, Grade
from .services import results_for


def ordered_enrollments(offering):
    return offering.enrollments.select_related('student__user').order_by(
        'student__user__last_name', 'student__user__first_name',
    )


class GradebookMixin:
    template_name = 'grades/gradebook.html'
    editable = False

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        offering = self.get_offering()
        enrollments = list(ordered_enrollments(offering))
        results = results_for(enrollments)
        assessments = list(offering.assessments.all())
        context['offering'] = offering
        context['assessments'] = assessments
        context['total_weight'] = sum(assessment.weight for assessment in assessments)
        context['rows'] = [(enrollment, results[enrollment.pk]) for enrollment in enrollments]
        context['editable'] = self.editable
        return context


class GradebookView(GradebookMixin, OwnOfferingMixin, TemplateView):
    editable = True

    def get_offering(self):
        return self.offering


class AdminGradebookView(GradebookMixin, AdminRequiredMixin, TemplateView):
    def get_offering(self):
        return get_object_or_404(
            CourseOffering.objects.select_related('course', 'term', 'instructor__user'),
            pk=self.kwargs['offering_pk'],
        )


class AdminOfferingListView(AdminRequiredMixin, SearchListView):
    template_name = 'grades/offering_list.html'
    paginate_by = 20
    queryset = CourseOffering.objects.select_related('course', 'term', 'instructor__user').annotate(
        components=Count('assessments', distinct=True),
        enrolled=Count('enrollments', distinct=True),
    ).order_by('-term__start_date', 'course__code')
    search_fields = ('course__code', 'course__name', 'group_name')
    filter_params = {'term': 'term_id'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['terms'] = Term.objects.all()
        return context


class OwnAssessmentMixin(InstructorRequiredMixin):
    def get_queryset(self):
        return Assessment.objects.filter(
            offering__instructor__user=self.request.user,
        ).select_related('offering__course', 'offering__term')

    @cached_property
    def assessment(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs['pk'])

    def get_gradebook_url(self, offering):
        return reverse('grades:gradebook', kwargs={'offering_pk': offering.pk})


class AssessmentCreateView(OwnOfferingMixin, PageContextMixin, SuccessMessageMixin, CreateView):
    form_class = AssessmentForm
    template_name = 'crud/form.html'
    page_title = 'New assessment'
    success_message = 'Assessment created.'

    def get_cancel_url(self):
        return reverse('grades:gradebook', kwargs={'offering_pk': self.offering.pk})

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['offering'] = self.offering
        return kwargs

    def get_success_url(self):
        return self.get_cancel_url()


class AssessmentUpdateView(OwnAssessmentMixin, PageContextMixin, SuccessMessageMixin, UpdateView):
    form_class = AssessmentForm
    template_name = 'crud/form.html'
    page_title = 'Edit assessment'
    success_message = 'Assessment saved.'

    def get_cancel_url(self):
        return self.get_gradebook_url(self.object.offering)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['offering'] = self.object.offering
        return kwargs

    def get_success_url(self):
        return self.get_cancel_url()


class AssessmentDeleteView(OwnAssessmentMixin, SafeDeleteView):
    page_title = 'Delete assessment'
    success_message = 'Assessment deleted.'
    warning = 'All scores entered for this assessment will be deleted too.'

    def get_success_url(self):
        return self.get_gradebook_url(self.object.offering)


class GradeEntryView(OwnAssessmentMixin, FormView):
    template_name = 'grades/grade_entry.html'

    def get_form(self, form_class=None):
        enrollments = {enrollment.pk: enrollment for enrollment in ordered_enrollments(self.assessment.offering)}
        kwargs = {'assessment': self.assessment, 'enrollments': enrollments}
        if self.request.method == 'POST':
            return ScoreFormSet(self.request.POST, **kwargs)
        saved = dict(self.assessment.grades.values_list('enrollment_id', 'score'))
        initial = [{'enrollment': pk, 'score': saved.get(pk)} for pk in enrollments]
        return ScoreFormSet(initial=initial, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['assessment'] = self.assessment
        context['offering'] = self.assessment.offering
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Scores saved.')
        return redirect(self.get_gradebook_url(self.assessment.offering))

    def form_invalid(self, form):
        messages.error(self.request, 'Some scores are invalid. Fix the highlighted rows.')
        return super().form_invalid(form)


class StudentResultsView(StudentRequiredMixin, TemplateView):
    template_name = 'grades/student_results.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        enrollments = list(
            Enrollment.objects.filter(student__user=self.request.user)
            .select_related('offering__course', 'offering__term', 'offering__instructor__user')
            .order_by('-offering__term__start_date', 'offering__course__code')
        )
        results = results_for(enrollments)
        grades = {
            (grade.enrollment_id, grade.assessment_id): grade
            for grade in Grade.objects.filter(enrollment__in=enrollments).annotate(
                open_requests=Count('requests', filter=Q(requests__status='pending')),
            )
        }
        context['rows'] = [
            (
                enrollment,
                results[enrollment.pk],
                [
                    (assessment, score, grades.get((enrollment.pk, assessment.pk)))
                    for assessment, score in results[enrollment.pk].entries
                ],
            )
            for enrollment in enrollments
        ]
        return context
