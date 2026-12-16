from dataclasses import dataclass

from django.db import transaction

from schedule.conflicts import enrollment_conflicts

from .models import CourseOffering, Enrollment


@dataclass
class EnrollmentResult:
    enrolled: int
    already_enrolled: int
    no_seat: int
    conflicts: int = 0


def enroll_students(offering, students):
    with transaction.atomic():
        offering = CourseOffering.objects.select_for_update().get(pk=offering.pk)
        taken = set(offering.enrollments.values_list('student_id', flat=True))
        seats = offering.capacity - len(taken)
        students = list(students)
        clashing = enrollment_conflicts(offering, [student.pk for student in students if student.pk not in taken])
        new_enrollments = []
        already_enrolled = 0
        no_seat = 0
        conflicts = 0
        for student in students:
            if student.pk in taken:
                already_enrolled += 1
            elif student.pk in clashing:
                conflicts += 1
            elif seats <= 0:
                no_seat += 1
            else:
                new_enrollments.append(Enrollment(offering=offering, student=student))
                seats -= 1
        Enrollment.objects.bulk_create(new_enrollments)
    return EnrollmentResult(len(new_enrollments), already_enrolled, no_seat, conflicts)
