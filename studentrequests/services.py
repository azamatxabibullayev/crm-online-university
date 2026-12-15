from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from accounts.roles import Role
from attendance.models import AttendanceRecord
from notifications.services import notify

from .models import StudentRequest


def reviewers_of(student_request):
    target = student_request.attendance_record or student_request.grade
    if target is not None and student_request.kind != StudentRequest.Kind.OTHER:
        return [target.enrollment.offering.instructor.user]
    return list(User.objects.filter(role=Role.ADMIN, is_active=True))


@transaction.atomic
def submit(student_request):
    student_request.save()
    notify(
        reviewers_of(student_request),
        'New request',
        f'{student_request.student}: {student_request.subject}',
        reverse('studentrequests:review_detail', kwargs={'pk': student_request.pk}),
    )


@transaction.atomic
def decide(student_request, reviewer, approve, response):
    locked = StudentRequest.objects.select_for_update().get(pk=student_request.pk)
    if locked.status != StudentRequest.Status.PENDING:
        return False
    locked.status = StudentRequest.Status.APPROVED if approve else StudentRequest.Status.REJECTED
    locked.response = response
    locked.reviewed_by = reviewer
    locked.reviewed_at = timezone.now()
    locked.save()
    if approve and locked.attendance_record_id:
        AttendanceRecord.objects.filter(pk=locked.attendance_record_id).update(status=AttendanceRecord.Status.EXCUSED)
    notify(
        [locked.student.user],
        f'Request {locked.get_status_display().lower()}',
        locked.subject,
        reverse('studentrequests:detail', kwargs={'pk': locked.pk}),
    )
    return True
