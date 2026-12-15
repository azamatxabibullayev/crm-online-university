from dataclasses import dataclass, field
from decimal import Decimal

from .models import Assessment, Grade

GRADE_SCALE = (
    (90, 'A'),
    (80, 'B'),
    (70, 'C'),
    (60, 'D'),
)
FAILING_LETTER = 'F'


def letter_for(percent):
    if percent is None:
        return None
    for threshold, letter in GRADE_SCALE:
        if percent >= threshold:
            return letter
    return FAILING_LETTER


@dataclass
class Result:
    entries: list = field(default_factory=list)

    @property
    def graded_weight(self):
        return sum(assessment.weight for assessment, score in self.entries if score is not None)

    @property
    def earned(self):
        return sum(
            score / assessment.max_score * assessment.weight
            for assessment, score in self.entries
            if score is not None
        ) or Decimal('0')

    @property
    def exact_percent(self):
        if not self.graded_weight:
            return None
        return self.earned / self.graded_weight * 100

    @property
    def graded_percent(self):
        if self.exact_percent is None:
            return None
        return round(self.exact_percent, 1)

    @property
    def overall_percent(self):
        if not self.entries:
            return None
        return round(self.earned, 1)

    @property
    def letter(self):
        return letter_for(self.exact_percent)


def results_for(enrollments):
    enrollments = list(enrollments)
    offering_ids = {enrollment.offering_id for enrollment in enrollments}
    assessments = {}
    for assessment in Assessment.objects.filter(offering_id__in=offering_ids):
        assessments.setdefault(assessment.offering_id, []).append(assessment)
    scores = {
        (grade.enrollment_id, grade.assessment_id): grade.score
        for grade in Grade.objects.filter(enrollment__in=enrollments)
    }
    return {
        enrollment.pk: Result([
            (assessment, scores.get((enrollment.pk, assessment.pk)))
            for assessment in assessments.get(enrollment.offering_id, [])
        ])
        for enrollment in enrollments
    }
