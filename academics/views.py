from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView, UpdateView

from accounts.permissions import AdminRequiredMixin, InstructorRequiredMixin, StudentRequiredMixin
from accounts.services import send_setup_link
from core.views import PageContextMixin, SafeDeleteView, SearchListView

from .forms import (
    BulkEnrollForm,
    CourseForm,
    CourseOfferingForm,
    InstructorForm,
    ProgramForm,
    StudentForm,
    TermForm,
)
from .models import (
    Course,
    CourseOffering,
    Enrollment,
    InstructorProfile,
    Program,
    StudentProfile,
    Term,
)
from .services import enroll_students


class AdminFormMixin(AdminRequiredMixin, PageContextMixin, SuccessMessageMixin):
    template_name = 'crud/form.html'

    def get_cancel_url(self):
        return self.success_url


class ProgramListView(AdminRequiredMixin, SearchListView):
    queryset = Program.objects.annotate(course_count=Count('courses', distinct=True), student_count=Count('students', distinct=True)).order_by('name')
    template_name = 'academics/program_list.html'
    search_fields = ('code', 'name')


class ProgramCreateView(AdminFormMixin, CreateView):
    form_class = ProgramForm
    model = Program
    success_url = reverse_lazy('academics:program_list')
    page_title = 'New program'
    success_message = 'Program created.'


class ProgramUpdateView(AdminFormMixin, UpdateView):
    form_class = ProgramForm
    model = Program
    success_url = reverse_lazy('academics:program_list')
    page_title = 'Edit program'
    success_message = 'Program saved.'


class ProgramDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = Program
    success_url = reverse_lazy('academics:program_list')
    page_title = 'Delete program'
    success_message = 'Program deleted.'
    protected_message = 'This program still has courses or students. Remove or move them first.'


class CourseListView(AdminRequiredMixin, SearchListView):
    queryset = Course.objects.select_related('program')
    template_name = 'academics/course_list.html'
    search_fields = ('code', 'name')
    filter_params = {'program': 'program_id'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['programs'] = Program.objects.all()
        return context


class CourseCreateView(AdminFormMixin, CreateView):
    form_class = CourseForm
    model = Course
    success_url = reverse_lazy('academics:course_list')
    page_title = 'New course'
    success_message = 'Course created.'


class CourseUpdateView(AdminFormMixin, UpdateView):
    form_class = CourseForm
    model = Course
    success_url = reverse_lazy('academics:course_list')
    page_title = 'Edit course'
    success_message = 'Course saved.'


class CourseDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = Course
    success_url = reverse_lazy('academics:course_list')
    page_title = 'Delete course'
    success_message = 'Course deleted.'
    protected_message = 'This course has offerings. Delete the offerings first.'


class TermListView(AdminRequiredMixin, SearchListView):
    queryset = Term.objects.all()
    template_name = 'academics/term_list.html'
    search_fields = ('name',)


class TermCreateView(AdminFormMixin, CreateView):
    form_class = TermForm
    model = Term
    success_url = reverse_lazy('academics:term_list')
    page_title = 'New term'
    success_message = 'Term created.'


class TermUpdateView(AdminFormMixin, UpdateView):
    form_class = TermForm
    model = Term
    success_url = reverse_lazy('academics:term_list')
    page_title = 'Edit term'
    success_message = 'Term saved.'


class TermDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = Term
    success_url = reverse_lazy('academics:term_list')
    page_title = 'Delete term'
    success_message = 'Term deleted.'
    protected_message = 'This term has offerings or admitted students.'


class OfferingListView(AdminRequiredMixin, SearchListView):
    queryset = CourseOffering.objects.select_related(
        'course', 'course__program', 'term', 'instructor__user',
    ).annotate(enrolled=Count('enrollments')).order_by('-term__start_date', 'course__code', 'group_name')
    template_name = 'academics/offering_list.html'
    search_fields = ('course__code', 'course__name', 'group_name')
    filter_params = {
        'term': 'term_id',
        'program': 'course__program_id',
        'instructor': 'instructor_id',
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['terms'] = Term.objects.all()
        context['programs'] = Program.objects.all()
        context['instructors'] = InstructorProfile.objects.select_related('user')
        return context


class OfferingCreateView(AdminFormMixin, CreateView):
    form_class = CourseOfferingForm
    model = CourseOffering
    success_url = reverse_lazy('academics:offering_list')
    page_title = 'New offering'
    success_message = 'Offering created.'

    def get_initial(self):
        term = Term.current()
        return {'term': term} if term else {}


class OfferingUpdateView(AdminFormMixin, UpdateView):
    form_class = CourseOfferingForm
    model = CourseOffering
    success_url = reverse_lazy('academics:offering_list')
    page_title = 'Edit offering'
    success_message = 'Offering saved.'


class OfferingDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = CourseOffering
    success_url = reverse_lazy('academics:offering_list')
    page_title = 'Delete offering'
    success_message = 'Offering deleted.'
    warning = 'Enrollments, class sessions, attendance, assessments, grades and schedule slots of this offering will be deleted too.'


class OfferingDetailView(AdminRequiredMixin, DetailView):
    queryset = CourseOffering.objects.select_related('course', 'course__program', 'term', 'instructor__user')
    template_name = 'academics/offering_detail.html'
    context_object_name = 'offering'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        enrollments = self.object.enrollments.select_related('student__user', 'student__program')
        context['enrollments'] = enrollments
        context['seats_left'] = self.object.capacity - len(enrollments)
        context['enroll_form'] = kwargs.get('enroll_form') or BulkEnrollForm()
        return context


class OfferingEnrollView(AdminRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        offering = get_object_or_404(CourseOffering, pk=pk)
        form = BulkEnrollForm(request.POST)
        if not form.is_valid():
            messages.error(request, 'Choose a program to enroll.')
            return redirect('academics:offering_detail', pk=pk)
        students = StudentProfile.objects.filter(program=form.cleaned_data['program'])
        if form.cleaned_data['admission_term']:
            students = students.filter(admission_term=form.cleaned_data['admission_term'])
        result = enroll_students(offering, students)
        messages.success(request, f'Enrolled {result.enrolled} student(s).')
        if result.already_enrolled:
            messages.info(request, f'{result.already_enrolled} student(s) were already enrolled.')
        if result.conflicts:
            messages.warning(request, f'{result.conflicts} student(s) were skipped because their schedule overlaps with this offering.')
        if result.no_seat:
            messages.warning(request, f'{result.no_seat} student(s) could not be enrolled because the offering is full.')
        return redirect('academics:offering_detail', pk=pk)


class EnrollmentRemoveView(AdminRequiredMixin, SafeDeleteView):
    model = Enrollment
    page_title = 'Remove student from offering'
    success_message = 'Student removed from the offering.'
    warning = 'The attendance records and grades of this student in the offering will be deleted too.'

    def get_queryset(self):
        return Enrollment.objects.select_related('student__user', 'offering__course').filter(offering_id=self.kwargs['offering_pk'])

    def get_success_url(self):
        return reverse('academics:offering_detail', kwargs={'pk': self.kwargs['offering_pk']})


class InstructorListView(AdminRequiredMixin, SearchListView):
    queryset = InstructorProfile.objects.select_related('user').annotate(offering_count=Count('offerings')).order_by('user__last_name', 'user__first_name')
    template_name = 'academics/instructor_list.html'
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'department', 'position')


class InstructorCreateView(AdminFormMixin, CreateView):
    form_class = InstructorForm
    model = InstructorProfile
    success_url = reverse_lazy('academics:instructor_list')
    page_title = 'New instructor'
    submit_label = 'Create and send setup link'

    def form_valid(self, form):
        response = super().form_valid(form)
        report_setup_link(self.request, self.object.user)
        return response


class InstructorUpdateView(AdminFormMixin, UpdateView):
    form_class = InstructorForm
    model = InstructorProfile
    success_url = reverse_lazy('academics:instructor_list')
    page_title = 'Edit instructor'
    success_message = 'Instructor saved.'


class InstructorDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = InstructorProfile
    success_url = reverse_lazy('academics:instructor_list')
    page_title = 'Delete instructor'
    success_message = 'Instructor deleted.'
    protected_message = 'This instructor teaches course offerings. Assign another instructor first.'

    def delete_object(self):
        self.object.user.delete()


class StudentListView(AdminRequiredMixin, SearchListView):
    queryset = StudentProfile.objects.select_related('user', 'program', 'admission_term')
    template_name = 'academics/student_list.html'
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'student_number')
    filter_params = {'program': 'program_id', 'term': 'admission_term_id'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['programs'] = Program.objects.all()
        context['terms'] = Term.objects.all()
        return context


class StudentCreateView(AdminFormMixin, CreateView):
    form_class = StudentForm
    model = StudentProfile
    success_url = reverse_lazy('academics:student_list')
    page_title = 'New student'
    submit_label = 'Create and send setup link'

    def form_valid(self, form):
        response = super().form_valid(form)
        report_setup_link(self.request, self.object.user)
        return response


class StudentUpdateView(AdminFormMixin, UpdateView):
    form_class = StudentForm
    model = StudentProfile
    success_url = reverse_lazy('academics:student_list')
    page_title = 'Edit student'
    success_message = 'Student saved.'


class StudentDeleteView(AdminRequiredMixin, SafeDeleteView):
    model = StudentProfile
    success_url = reverse_lazy('academics:student_list')
    page_title = 'Delete student'
    success_message = 'Student deleted.'
    warning = 'The account, enrollments, attendance records and grades of this student will be deleted too.'

    def delete_object(self):
        self.object.user.delete()


class ResendSetupLinkView(AdminRequiredMixin, View):
    http_method_names = ['post']
    model = None
    success_url_name = ''

    def post(self, request, pk):
        profile = get_object_or_404(self.model.objects.select_related('user'), pk=pk)
        report_setup_link(request, profile.user)
        return redirect(self.success_url_name)


class InstructorResendSetupLinkView(ResendSetupLinkView):
    model = InstructorProfile
    success_url_name = 'academics:instructor_list'


class StudentResendSetupLinkView(ResendSetupLinkView):
    model = StudentProfile
    success_url_name = 'academics:student_list'


def report_setup_link(request, user):
    if send_setup_link(user, request):
        messages.success(request, f'Setup link sent to {user.email}.')
    else:
        messages.warning(request, f'The account exists, but the email to {user.email} could not be sent. Use "Resend setup link" later.')


class TeachingOfferingListView(InstructorRequiredMixin, SearchListView):
    template_name = 'academics/teaching_offering_list.html'
    filter_params = {'term': 'term_id'}

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.current_term = Term.current()

    def get_queryset(self):
        queryset = CourseOffering.objects.filter(instructor__user=self.request.user).select_related(
            'course', 'term',
        ).annotate(enrolled=Count('enrollments')).order_by('-term__start_date', 'course__code', 'group_name')
        if 'term' not in self.request.GET and self.current_term:
            queryset = queryset.filter(term=self.current_term)
        return self.apply_filters(queryset)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        default_term = str(self.current_term.pk) if self.current_term else ''
        context['terms'] = Term.objects.all()
        context['selected_term'] = self.request.GET.get('term', default_term)
        return context


class TeachingOfferingDetailView(InstructorRequiredMixin, DetailView):
    template_name = 'academics/teaching_offering_detail.html'
    context_object_name = 'offering'

    def get_queryset(self):
        return CourseOffering.objects.filter(instructor__user=self.request.user).select_related('course', 'term')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['enrollments'] = self.object.enrollments.select_related('student__user', 'student__program')
        return context


class MyCoursesView(StudentRequiredMixin, TemplateView):
    template_name = 'academics/my_courses.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = StudentProfile.objects.select_related('program', 'admission_term', 'user').get(user=self.request.user)
        term = Term.current()
        offerings = CourseOffering.objects.none()
        if term:
            offerings = CourseOffering.objects.filter(
                enrollments__student=student, term=term,
            ).select_related('course', 'instructor__user')
        context['student'] = student
        context['term'] = term
        context['offerings'] = offerings
        return context
