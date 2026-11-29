from django.db import models

from academics.models import CourseOffering, Enrollment


class ClassSession(models.Model):
    offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='sessions')
    date = models.DateField()
    topic = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-date']
        constraints = [
            models.UniqueConstraint(fields=['offering', 'date'], name='unique_session_per_day'),
        ]

    def __str__(self):
        return f'{self.offering} on {self.date}'


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'
        EXCUSED = 'excused', 'Excused'

    session = models.ForeignKey(ClassSession, on_delete=models.CASCADE, related_name='records')
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PRESENT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['session', 'enrollment'], name='unique_record_per_session'),
        ]

    def __str__(self):
        return f'{self.enrollment.student} {self.status} on {self.session.date}'
