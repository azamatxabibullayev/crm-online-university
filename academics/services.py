from dataclasses import dataclass

from django.db import transaction

from .models import CourseOffering, Enrollment


@dataclass
class EnrollmentResult:
    enrolled: int
    already_enrolled: int
    no_seat: int


def enroll_students(offering, students):
    with transaction.atomic():
        offering = CourseOffering.objects.select_for_update().get(pk=offering.pk)
        taken = set(offering.enrollments.values_list('student_id', flat=True))
        seats = offering.capacity - len(taken)
        new_enrollments = []
        already_enrolled = 0
        no_seat = 0
        for student in students:
            if student.pk in taken:
                already_enrolled += 1
            elif seats <= 0:
                no_seat += 1
            else:
                new_enrollments.append(Enrollment(offering=offering, student=student))
                seats -= 1
        Enrollment.objects.bulk_create(new_enrollments)
    return EnrollmentResult(len(new_enrollments), already_enrolled, no_seat)
