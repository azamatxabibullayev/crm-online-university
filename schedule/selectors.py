import datetime

from accounts.roles import Role

from .models import ScheduleSlot


def slots_for(user):
    slots = ScheduleSlot.objects.select_related('offering__course', 'offering__term', 'offering__instructor__user')
    if user.role == Role.ADMIN:
        return slots
    if user.role == Role.INSTRUCTOR:
        return slots.filter(offering__instructor__user=user)
    if user.role == Role.STUDENT:
        return slots.filter(offering__enrollments__student__user=user)
    return slots.none()


def slots_today(user, today=None):
    today = today or datetime.date.today()
    return list(
        slots_for(user).filter(
            weekday=today.weekday(),
            offering__term__start_date__lte=today,
            offering__term__end_date__gte=today,
        )
    )
