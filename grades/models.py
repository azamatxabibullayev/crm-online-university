from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Sum

from academics.models import CourseOffering, Enrollment

MAX_TOTAL_WEIGHT = 100


class Assessment(models.Model):
    class Kind(models.TextChoices):
        MIDTERM = 'midterm', 'Midterm'
        FINAL = 'final', 'Final'
        QUIZ = 'quiz', 'Quiz'
        ASSIGNMENT = 'assignment', 'Assignment'
        PROJECT = 'project', 'Project'

    offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='assessments')
    title = models.CharField(max_length=120)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.ASSIGNMENT)
    weight = models.PositiveSmallIntegerField(
        help_text='Share of the final result, in percent.',
        validators=[MinValueValidator(1), MaxValueValidator(MAX_TOTAL_WEIGHT)],
    )
    max_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=Decimal('100'), validators=[MinValueValidator(Decimal('0.01'))],
    )
    due_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['due_date', 'id']

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.offering_id is None or self.weight is None:
            return
        others = Assessment.objects.filter(offering_id=self.offering_id).exclude(pk=self.pk)
        used = others.aggregate(total=Sum('weight'))['total'] or 0
        if used + self.weight > MAX_TOTAL_WEIGHT:
            raise ValidationError({
                'weight': f'Weights in one offering cannot exceed {MAX_TOTAL_WEIGHT}%. {MAX_TOTAL_WEIGHT - used}% is left.',
            })


class Grade(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='grades')
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='grades')
    score = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(fields=['assessment', 'enrollment'], name='unique_grade_per_assessment'),
        ]

    def __str__(self):
        return f'{self.enrollment.student}: {self.score}/{self.assessment.max_score}'

    def clean(self):
        super().clean()
        if self.assessment_id is None or self.enrollment_id is None:
            return
        if self.enrollment.offering_id != self.assessment.offering_id:
            raise ValidationError('The student is not enrolled in the offering of this assessment.')
        if self.score is not None and self.score > self.assessment.max_score:
            raise ValidationError({'score': f'The score cannot exceed {float(self.assessment.max_score):g}.'})
