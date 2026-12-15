from django import forms
from django.db import transaction

from accounts.models import User
from accounts.roles import Role
from accounts.services import create_account
from accounts.validators import validate_phone
from core.widgets import DateInput

from .models import Course, CourseOffering, InstructorProfile, Program, StudentProfile, Term


class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ['code', 'name']


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['code', 'name', 'credits', 'program']


class TermForm(forms.ModelForm):
    class Meta:
        model = Term
        fields = ['name', 'start_date', 'end_date', 'is_current']
        widgets = {'start_date': DateInput(), 'end_date': DateInput()}
        labels = {'is_current': 'Current term'}
        help_texts = {'is_current': 'Making this term current clears the flag on the previous one.'}


class CourseOfferingForm(forms.ModelForm):
    class Meta:
        model = CourseOffering
        fields = ['course', 'term', 'instructor', 'group_name', 'capacity']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = Course.objects.order_by('code')
        self.fields['instructor'].queryset = InstructorProfile.objects.select_related('user')

    def clean_capacity(self):
        capacity = self.cleaned_data['capacity']
        if self.instance.pk and capacity < self.instance.enrollments.count():
            raise forms.ValidationError('Capacity cannot be lower than the number of enrolled students.')
        return capacity


class BulkEnrollForm(forms.Form):
    program = forms.ModelChoiceField(Program.objects.all())
    admission_term = forms.ModelChoiceField(
        Term.objects.all(),
        required=False,
        empty_label='Any term',
        label='Admitted in',
    )


class PersonForm(forms.ModelForm):
    role = None

    email = forms.EmailField()
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone = forms.CharField(
        max_length=20,
        required=False,
        validators=[validate_phone],
        widget=forms.TextInput(attrs={'type': 'tel', 'inputmode': 'tel', 'autocomplete': 'tel'}),
    )

    user_fields = ('email', 'first_name', 'last_name', 'phone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            for name in self.user_fields:
                self.fields[name].initial = getattr(self.instance.user, name)

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        existing = User.objects.filter(email=email)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.user_id)
        if existing.exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email

    @transaction.atomic
    def save(self, commit=True):
        profile = super().save(commit=False)
        is_new = profile.pk is None
        user = User(role=self.role) if is_new else profile.user
        for name in self.user_fields:
            setattr(user, name, self.cleaned_data[name])
        if is_new:
            create_account(user)
        else:
            user.save()
        profile.user = user
        profile.save()
        return profile


class InstructorForm(PersonForm):
    role = Role.INSTRUCTOR
    field_order = ['email', 'first_name', 'last_name', 'phone', 'department', 'position']

    class Meta:
        model = InstructorProfile
        fields = ['department', 'position']


class StudentForm(PersonForm):
    role = Role.STUDENT
    field_order = ['email', 'first_name', 'last_name', 'phone', 'student_number', 'program', 'admission_term']

    class Meta:
        model = StudentProfile
        fields = ['student_number', 'program', 'admission_term']
