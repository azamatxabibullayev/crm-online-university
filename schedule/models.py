from django.core.exceptions import ValidationError
from django.db import models

from academics.models import CourseOffering

from .conflicts import slot_conflicts


class ScheduleSlot(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='slots')
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=40)

    class Meta:
        ordering = ['weekday', 'start_time']

    def __str__(self):
        return f'{self.offering} {self.get_weekday_display()} {self.start_time:%H:%M}-{self.end_time:%H:%M}'

    def clean(self):
        super().clean()
        if self.start_time is None or self.end_time is None:
            return
        if self.end_time <= self.start_time:
            raise ValidationError({'end_time': 'The end time must be after the start time.'})
        if self.offering_id is None or self.weekday is None:
            return
        self.room = self.room.strip()
        overlapping = ScheduleSlot.objects.filter(
            weekday=self.weekday, start_time__lt=self.end_time, end_time__gt=self.start_time,
        ).exclude(pk=self.pk).select_related('offering__course')
        if overlapping.filter(offering_id=self.offering_id).exists():
            raise ValidationError('This offering already has a class at that time.')
        if overlapping.filter(offering__instructor_id=self.offering.instructor_id).exists():
            raise ValidationError('The instructor already teaches another class at that time.')
        if self.room and overlapping.filter(room__iexact=self.room).exists():
            raise ValidationError(f'Room {self.room} is already booked at that time.')
        count, courses = slot_conflicts(self.offering, self.weekday, self.start_time, self.end_time)
        if count:
            raise ValidationError(
                f'{count} enrolled student{"s" if count != 1 else ""} already ha{"ve" if count != 1 else "s"} '
                f'a class at that time: {", ".join(courses)}.'
            )
