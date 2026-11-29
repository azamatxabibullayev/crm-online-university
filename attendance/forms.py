from django import forms
from django.db import transaction

from core.widgets import DateInput

from .models import AttendanceRecord, ClassSession


class SessionForm(forms.ModelForm):
    class Meta:
        model = ClassSession
        fields = ['date', 'topic']
        widgets = {'date': DateInput()}

    def __init__(self, *args, offering, **kwargs):
        super().__init__(*args, **kwargs)
        self.offering = offering

    def clean_date(self):
        date = self.cleaned_data['date']
        term = self.offering.term
        if not term.start_date <= date <= term.end_date:
            raise forms.ValidationError(
                f'The date must fall within {term.name} ({term.start_date:%d %b %Y} to {term.end_date:%d %b %Y}).'
            )
        duplicates = ClassSession.objects.filter(offering=self.offering, date=date)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError('A session already exists on this date.')
        return date


class AttendanceForm(forms.Form):
    def __init__(self, session, enrollments, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = session
        self.enrollments = list(enrollments)
        saved = dict(session.records.values_list('enrollment_id', 'status'))
        for enrollment in self.enrollments:
            self.fields[self.field_name(enrollment)] = forms.ChoiceField(
                choices=AttendanceRecord.Status.choices,
                widget=forms.RadioSelect,
                initial=saved.get(enrollment.pk, AttendanceRecord.Status.PRESENT),
                label=enrollment.student.user.get_full_name(),
            )

    @staticmethod
    def field_name(enrollment):
        return f'status_{enrollment.pk}'

    @property
    def rows(self):
        return [(enrollment, self[self.field_name(enrollment)]) for enrollment in self.enrollments]

    @transaction.atomic
    def save(self):
        existing = {record.enrollment_id: record for record in self.session.records.all()}
        created = []
        changed = []
        for enrollment in self.enrollments:
            status = self.cleaned_data[self.field_name(enrollment)]
            record = existing.get(enrollment.pk)
            if record is None:
                created.append(AttendanceRecord(session=self.session, enrollment=enrollment, status=status))
            elif record.status != status:
                record.status = status
                changed.append(record)
        AttendanceRecord.objects.bulk_create(created)
        AttendanceRecord.objects.bulk_update(changed, ['status'])
