from django.db.models import Q

from accounts.roles import Role

from .models import StudentRequest

RELATED = (
    'student__user',
    'attendance_record__session',
    'attendance_record__enrollment__offering__course',
    'attendance_record__enrollment__offering__instructor__user',
    'grade__assessment',
    'grade__enrollment__offering__course',
    'grade__enrollment__offering__instructor__user',
    'reviewed_by',
)


def requests_of(student):
    return StudentRequest.objects.filter(student=student).select_related(*RELATED)


def reviewable_by(user):
    requests = StudentRequest.objects.select_related(*RELATED)
    if user.role == Role.ADMIN:
        return requests
    own = Q(attendance_record__enrollment__offering__instructor__user=user) | Q(
        grade__enrollment__offering__instructor__user=user,
    )
    return requests.filter(own, kind__in=(StudentRequest.Kind.ABSENCE_EXCUSE, StudentRequest.Kind.GRADE_REVIEW))
