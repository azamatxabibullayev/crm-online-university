from django.db.models import Q

from academics.models import Enrollment


def overlap_q(weekday, start_time, end_time, prefix='offering__slots__'):
    return Q(**{
        f'{prefix}weekday': weekday,
        f'{prefix}start_time__lt': end_time,
        f'{prefix}end_time__gt': start_time,
    })


def slot_conflicts(offering, weekday, start_time, end_time):
    classmates = Enrollment.objects.filter(offering_id=offering.pk).values('student_id')
    rows = (
        Enrollment.objects.filter(
            overlap_q(weekday, start_time, end_time),
            student_id__in=classmates,
            offering__term_id=offering.term_id,
        )
        .exclude(offering_id=offering.pk)
        .values_list('student_id', 'offering__course__code')
        .distinct()
    )
    students = set()
    courses = set()
    for student_id, code in rows:
        students.add(student_id)
        courses.add(code)
    return len(students), sorted(courses)


def enrollment_conflicts(offering, student_ids):
    slots = list(offering.slots.values_list('weekday', 'start_time', 'end_time'))
    if not slots or not student_ids:
        return set()
    clash = Q()
    for weekday, start_time, end_time in slots:
        clash |= overlap_q(weekday, start_time, end_time)
    return set(
        Enrollment.objects.filter(clash, student_id__in=student_ids, offering__term_id=offering.term_id)
        .exclude(offering_id=offering.pk)
        .values_list('student_id', flat=True)
    )
