from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView

from accounts.permissions import AdminOrInstructorRequiredMixin, StudentRequiredMixin
from attendance.models import AttendanceRecord
from core.views import PageContextMixin, SearchListView
from grades.models import Grade

from .forms import DecisionForm, RequestForm
from .models import StudentRequest
from .selectors import requests_of, reviewable_by
from .services import decide, submit


class MyRequestListView(StudentRequiredMixin, SearchListView):
    template_name = 'studentrequests/my_list.html'
    search_fields = ('subject',)
    filter_params = {'status': 'status', 'kind': 'kind'}

    def get_queryset(self):
        self.queryset = requests_of(self.request.user.student_profile)
        return super().get_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = StudentRequest.Status.choices
        context['kinds'] = StudentRequest.Kind.choices
        return context


class RequestCreateView(StudentRequiredMixin, PageContextMixin, CreateView):
    form_class = RequestForm
    template_name = 'crud/form.html'
    page_title = 'New request'
    submit_label = 'Send request'

    def get_cancel_url(self):
        return reverse('studentrequests:my_list')

    def get_success_url(self):
        return self.get_cancel_url()

    def get_initial(self):
        student = self.request.user.student_profile
        record_id = self.request.GET.get('attendance_record', '')
        grade_id = self.request.GET.get('grade', '')
        if record_id.isdigit() and AttendanceRecord.objects.filter(pk=record_id, enrollment__student=student).exists():
            return {'kind': StudentRequest.Kind.ABSENCE_EXCUSE, 'attendance_record': record_id}
        if grade_id.isdigit() and Grade.objects.filter(pk=grade_id, enrollment__student=student).exists():
            return {'kind': StudentRequest.Kind.GRADE_REVIEW, 'grade': grade_id}
        return {}

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['student'] = self.request.user.student_profile
        return kwargs

    def form_valid(self, form):
        submit(form.instance)
        messages.success(self.request, 'Request sent.')
        return redirect(self.get_success_url())


class MyRequestDetailView(StudentRequiredMixin, DetailView):
    template_name = 'studentrequests/detail.html'
    context_object_name = 'student_request'

    def get_queryset(self):
        return requests_of(self.request.user.student_profile)


class RequestCancelView(StudentRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        student_request = get_object_or_404(requests_of(request.user.student_profile), pk=pk)
        if student_request.is_pending:
            student_request.delete()
            messages.success(request, 'Request cancelled.')
        else:
            messages.error(request, 'Only pending requests can be cancelled.')
        return redirect('studentrequests:my_list')


class ReviewListView(AdminOrInstructorRequiredMixin, SearchListView):
    template_name = 'studentrequests/review_list.html'
    search_fields = ('subject', 'student__user__first_name', 'student__user__last_name', 'student__student_number')
    filter_params = {'status': 'status', 'kind': 'kind'}

    def get_queryset(self):
        self.queryset = reviewable_by(self.request.user)
        return super().get_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = StudentRequest.Status.choices
        context['kinds'] = StudentRequest.Kind.choices
        return context


class ReviewDetailView(AdminOrInstructorRequiredMixin, DetailView):
    template_name = 'studentrequests/review_detail.html'
    context_object_name = 'student_request'

    def get_queryset(self):
        return reviewable_by(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['decision_form'] = DecisionForm()
        return context


class DecideView(AdminOrInstructorRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        student_request = get_object_or_404(reviewable_by(request.user), pk=pk)
        form = DecisionForm(request.POST)
        if not form.is_valid():
            for errors in form.errors.values():
                for error in errors:
                    messages.error(request, error)
        elif decide(student_request, request.user, form.cleaned_data['decision'] == 'approve', form.cleaned_data['response'].strip()):
            messages.success(request, 'Decision saved.')
        else:
            messages.error(request, 'This request has already been decided.')
        return redirect('studentrequests:review_detail', pk=pk)
