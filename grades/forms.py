from decimal import Decimal

from django import forms
from django.db import transaction
from django.db.models import Max
from django.forms import BaseFormSet, formset_factory
from django.urls import reverse
from django.utils import timezone

from core.widgets import DateInput
from notifications.services import notify

from .models import Assessment, Grade


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ['title', 'kind', 'weight', 'max_score', 'due_date']
        widgets = {'due_date': DateInput()}

    def __init__(self, *args, offering, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.offering = offering

    def clean_max_score(self):
        max_score = self.cleaned_data['max_score']
        if self.instance.pk:
            highest = self.instance.grades.aggregate(highest=Max('score'))['highest']
            if highest is not None and max_score < highest:
                raise forms.ValidationError(f'A student already has {float(highest):g}. The maximum cannot be lower.')
        return max_score


class ScoreForm(forms.Form):
    enrollment = forms.IntegerField(widget=forms.HiddenInput)
    score = forms.DecimalField(min_value=Decimal('0'), max_digits=6, decimal_places=2, required=False)

    def __init__(self, *args, assessment, enrollments, **kwargs):
        super().__init__(*args, **kwargs)
        self.assessment = assessment
        self.enrollments = enrollments
        self.fields['score'].widget.attrs.update({'min': 0, 'max': assessment.max_score, 'step': '0.01', 'inputmode': 'decimal'})

    @property
    def student_enrollment(self):
        try:
            return self.enrollments.get(int(self['enrollment'].value()))
        except (TypeError, ValueError):
            return None

    def clean_enrollment(self):
        enrollment = self.enrollments.get(self.cleaned_data['enrollment'])
        if enrollment is None:
            raise forms.ValidationError('This student is not enrolled in the offering.')
        return enrollment

    def clean_score(self):
        score = self.cleaned_data['score']
        if score is not None and score > self.assessment.max_score:
            raise forms.ValidationError(f'The score cannot exceed {float(self.assessment.max_score):g}.')
        return score


class BaseScoreFormSet(BaseFormSet):
    def __init__(self, *args, assessment, enrollments, **kwargs):
        self.assessment = assessment
        super().__init__(*args, form_kwargs={'assessment': assessment, 'enrollments': enrollments}, **kwargs)

    def clean(self):
        if any(self.errors):
            return
        seen = set()
        for form in self.forms:
            enrollment = form.cleaned_data['enrollment']
            if enrollment.pk in seen:
                raise forms.ValidationError('A student appears more than once.')
            seen.add(enrollment.pk)

    @transaction.atomic
    def save(self):
        assessment = self.assessment
        existing = {grade.enrollment_id: grade for grade in assessment.grades.all()}
        created, changed, removed, touched = [], [], [], []
        now = timezone.now()
        for form in self.forms:
            enrollment = form.cleaned_data['enrollment']
            score = form.cleaned_data['score']
            grade = existing.get(enrollment.pk)
            if score is None:
                if grade:
                    removed.append(grade.pk)
            elif grade is None:
                created.append(Grade(assessment=assessment, enrollment=enrollment, score=score))
                touched.append(enrollment.student.user)
            elif grade.score != score:
                grade.score = score
                grade.updated_at = now
                changed.append(grade)
                touched.append(enrollment.student.user)
        Grade.objects.bulk_create(created)
        Grade.objects.bulk_update(changed, ['score', 'updated_at'])
        Grade.objects.filter(pk__in=removed).delete()
        notify(
            touched,
            'New grade',
            f'{assessment.title}, {assessment.offering.course.code}',
            reverse('grades:student_results'),
        )


ScoreFormSet = formset_factory(ScoreForm, formset=BaseScoreFormSet, extra=0)
