from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from academics.models import StudentProfile
from attendance.models import AttendanceRecord
from grades.models import Grade


class StudentRequest(models.Model):
    class Kind(models.TextChoices):
        ABSENCE_EXCUSE = 'absence_excuse', 'Absence excuse'
        GRADE_REVIEW = 'grade_review', 'Grade review'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='requests')
    kind = models.CharField(max_length=20, choices=Kind.choices)
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=2000)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    response = models.TextField(max_length=2000, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_requests',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    attendance_record = models.ForeignKey(
        AttendanceRecord, null=True, blank=True, on_delete=models.SET_NULL, related_name='requests',
    )
    grade = models.ForeignKey(Grade, null=True, blank=True, on_delete=models.SET_NULL, related_name='requests')

    class Meta:
        ordering = ['-created_at', '-id']
        constraints = [
            models.UniqueConstraint(
                fields=['attendance_record'],
                condition=Q(status='pending'),
                name='one_pending_request_per_record',
            ),
            models.UniqueConstraint(
                fields=['grade'],
                condition=Q(status='pending'),
                name='one_pending_request_per_grade',
            ),
        ]

    def __str__(self):
        return self.subject

    @property
    def is_pending(self):
        return self.status == self.Status.PENDING

    def clean(self):
        super().clean()
        if self.student_id is None:
            return
        if self.kind == self.Kind.ABSENCE_EXCUSE:
            self.clean_target('attendance_record', self.grade_id, 'Choose the attendance record to excuse.')
        elif self.kind == self.Kind.GRADE_REVIEW:
            self.clean_target('grade', self.attendance_record_id, 'Choose the grade to review.')
        elif self.attendance_record_id or self.grade_id:
            raise ValidationError('This kind of request cannot be linked to a record.')

    def clean_target(self, field, stray_id, missing_message):
        target = getattr(self, field)
        if target is None:
            raise ValidationError({field: missing_message})
        if stray_id:
            raise ValidationError('This kind of request cannot be linked to both an attendance record and a grade.')
        if target.enrollment.student_id != self.student_id:
            raise ValidationError({field: 'This record does not belong to you.'})
        if field == 'attendance_record' and target.status not in (
            AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.LATE,
        ):
            raise ValidationError({field: 'Only absences and late arrivals can be excused.'})
        if self.is_pending:
            duplicates = StudentRequest.objects.filter(
                status=self.Status.PENDING, **{field: target},
            ).exclude(pk=self.pk)
            if duplicates.exists():
                raise ValidationError({field: 'A request for this record is already pending.'})
