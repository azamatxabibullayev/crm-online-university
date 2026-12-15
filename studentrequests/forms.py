from django import forms

from attendance.models import AttendanceRecord
from grades.models import Grade

from .models import StudentRequest


def describe_record(record):
    offering = record.enrollment.offering
    return f'{offering.course.code} · {record.session.date:%d %b %Y} · {record.get_status_display()}'


def describe_grade(grade):
    offering = grade.enrollment.offering
    return f'{offering.course.code} · {grade.assessment.title} · {float(grade.score):g}/{float(grade.assessment.max_score):g}'


class RequestForm(forms.ModelForm):
    class Meta:
        model = StudentRequest
        fields = ['kind', 'subject', 'message', 'attendance_record', 'grade']
        widgets = {'message': forms.Textarea(attrs={'rows': 6})}

    def __init__(self, *args, student, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.student = student
        records = AttendanceRecord.objects.filter(
            enrollment__student=student,
            status__in=(AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.LATE),
        ).select_related('session', 'enrollment__offering__course').order_by('-session__date')
        grades = Grade.objects.filter(enrollment__student=student).select_related(
            'assessment', 'enrollment__offering__course',
        )
        self.fields['attendance_record'].queryset = records
        self.fields['attendance_record'].label_from_instance = describe_record
        self.fields['attendance_record'].help_text = 'Needed for an absence excuse.'
        self.fields['grade'].queryset = grades
        self.fields['grade'].label_from_instance = describe_grade
        self.fields['grade'].help_text = 'Needed for a grade review.'

    def clean(self):
        cleaned = super().clean()
        kind = cleaned.get('kind')
        if kind != StudentRequest.Kind.ABSENCE_EXCUSE:
            cleaned['attendance_record'] = None
        if kind != StudentRequest.Kind.GRADE_REVIEW:
            cleaned['grade'] = None
        return cleaned


class DecisionForm(forms.Form):
    decision = forms.ChoiceField(choices=[('approve', 'Approve'), ('reject', 'Reject')])
    response = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}), max_length=2000, required=False,
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('decision') == 'reject' and not cleaned.get('response', '').strip():
            self.add_error('response', 'Explain why the request is rejected.')
        return cleaned
