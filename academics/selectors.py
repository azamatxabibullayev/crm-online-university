from accounts.roles import Role

from .models import CourseOffering


def offerings_for(user):
    offerings = CourseOffering.objects.select_related('course', 'course__program', 'term', 'instructor__user')
    if user.role == Role.ADMIN:
        return offerings
    if user.role == Role.INSTRUCTOR:
        return offerings.filter(instructor__user=user)
    if user.role == Role.STUDENT:
        return offerings.filter(enrollments__student__user=user)
    return offerings.none()
