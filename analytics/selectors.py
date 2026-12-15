from dataclasses import dataclass, field
from decimal import Decimal

from django.db.models import ExpressionWrapper, F, FloatField, Sum
from django.db.models.functions import Cast

from academics.models import CourseOffering, Enrollment
from accounts.roles import Role
from attendance.selectors import Tally, tallies
from grades.models import Grade
from grades.services import letter_for

ATTENDANCE_RISK_BELOW = 75
RISK_LETTERS = ('D', 'F')


@dataclass
class StudentRow:
    enrollment: object
    tally: Tally
    percent: object = None
    reasons: list = field(default_factory=list)

    @property
    def letter(self):
        return letter_for(self.percent)

    @property
    def at_risk(self):
        return bool(self.reasons)


@dataclass
class OfferingStats:
    offering: object
    rows: list

    @property
    def attendance_rate(self):
        total = Tally()
        for row in self.rows:
            total = total + row.tally
        return total.rate

    @property
    def average_percent(self):
        percents = [row.percent for row in self.rows if row.percent is not None]
        if not percents:
            return None
        return round(sum(percents) / len(percents), 1)

    @property
    def at_risk(self):
        return [row for row in self.rows if row.at_risk]

    @property
    def distribution(self):
        counts = {letter: 0 for letter in ('A', 'B', 'C', 'D', 'F')}
        for row in self.rows:
            if row.letter:
                counts[row.letter] += 1
        return counts


def graded_percents(offering_ids=None, student_ids=None):
    grades = Grade.objects.order_by()
    if offering_ids is not None:
        grades = grades.filter(enrollment__offering_id__in=offering_ids)
    if student_ids is not None:
        grades = grades.filter(enrollment__student_id__in=student_ids)
    earned = ExpressionWrapper(
        Cast('score', FloatField()) * F('assessment__weight') / Cast('assessment__max_score', FloatField()),
        output_field=FloatField(),
    )
    rows = grades.values('enrollment_id').annotate(earned=Sum(earned), weight=Sum('assessment__weight'))
    return {
        row['enrollment_id']: Decimal(str(row['earned'] / row['weight'] * 100)) for row in rows if row['weight']
    }


def flag(row):
    if row.tally.rate is not None and row.tally.rate < ATTENDANCE_RISK_BELOW:
        row.reasons.append(f'Attendance below {ATTENDANCE_RISK_BELOW}%')
    if row.letter in RISK_LETTERS:
        row.reasons.append(f'Grade {row.letter}')


def stats_for(offerings):
    offerings = list(offerings)
    ids = [offering.pk for offering in offerings]
    enrollments = Enrollment.objects.filter(offering_id__in=ids).select_related('student__user')
    by_offering = {offering.pk: [] for offering in offerings}
    for enrollment in enrollments:
        by_offering[enrollment.offering_id].append(enrollment)
    attendance = tallies(offering_ids=ids)
    percents = graded_percents(offering_ids=ids)
    result = []
    for offering in offerings:
        rows = []
        for enrollment in by_offering[offering.pk]:
            row = StudentRow(
                enrollment,
                attendance.get((offering.pk, enrollment.student_id), Tally()),
                percents.get(enrollment.pk),
            )
            flag(row)
            rows.append(row)
        result.append(OfferingStats(offering, rows))
    return result


def offerings_in_scope(user):
    offerings = CourseOffering.objects.select_related('course', 'term', 'instructor__user')
    if user.role == Role.INSTRUCTOR:
        return offerings.filter(instructor__user=user)
    return offerings


def student_rows(student):
    enrollments = list(
        Enrollment.objects.filter(student=student)
        .select_related('offering__course', 'offering__term')
        .order_by('-offering__term__start_date', 'offering__course__code')
    )
    attendance = tallies(student_ids=[student.pk])
    percents = graded_percents(student_ids=[student.pk])
    rows = []
    for enrollment in enrollments:
        row = StudentRow(
            enrollment,
            attendance.get((enrollment.offering_id, student.pk), Tally()),
            percents.get(enrollment.pk),
        )
        flag(row)
        rows.append(row)
    return rows
