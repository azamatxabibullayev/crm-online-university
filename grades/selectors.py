from django.db.models import Count

from academics.models import CourseOffering, Enrollment, Term

from .models import Grade
from .services import results_for


def grading_progress(user):
    term = Term.current()
    if term is None:
        return []
    offerings = list(
        CourseOffering.objects.filter(instructor__user=user, term=term)
        .select_related('course')
        .annotate(enrolled=Count('enrollments', distinct=True), components=Count('assessments', distinct=True))
        .order_by('course__code')
    )
    scored = dict(
        Grade.objects.filter(assessment__offering__in=offerings)
        .order_by()
        .values_list('assessment__offering_id')
        .annotate(total=Count('id'))
    )
    return [
        (offering, offering.components, offering.enrolled * offering.components - scored.get(offering.pk, 0))
        for offering in offerings
    ]


def current_standing(user):
    term = Term.current()
    if term is None:
        return []
    enrollments = list(
        Enrollment.objects.filter(student__user=user, offering__term=term)
        .select_related('offering__course')
        .order_by('offering__course__code')
    )
    results = results_for(enrollments)
    return [(enrollment, results[enrollment.pk]) for enrollment in enrollments]
