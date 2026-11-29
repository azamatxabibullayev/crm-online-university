from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models import Q


class Program(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    credits = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)])
    program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name='courses')

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f'{self.code} {self.name}'


class Term(models.Model):
    name = models.CharField(max_length=100, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']
        constraints = [
            models.UniqueConstraint(
                fields=['is_current'],
                condition=Q(is_current=True),
                name='only_one_current_term',
            ),
        ]

    def __str__(self):
        return self.name

    @classmethod
    def current(cls):
        return cls.objects.filter(is_current=True).first()

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError({'end_date': 'The end date must be after the start date.'})

    def validate_constraints(self, exclude=None):
        super().validate_constraints({*(exclude or ()), 'is_current'})

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.is_current:
                Term.objects.filter(is_current=True).exclude(pk=self.pk).update(is_current=False)
            super().save(*args, **kwargs)


class InstructorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='instructor_profile')
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=100)

    class Meta:
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return self.user.get_full_name()


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    student_number = models.CharField('student ID', max_length=20, unique=True)
    program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name='students')
    admission_term = models.ForeignKey(Term, on_delete=models.PROTECT, related_name='admitted_students')

    class Meta:
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return self.user.get_full_name()


class CourseOffering(models.Model):
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='offerings')
    term = models.ForeignKey(Term, on_delete=models.PROTECT, related_name='offerings')
    instructor = models.ForeignKey(InstructorProfile, on_delete=models.PROTECT, related_name='offerings')
    group_name = models.CharField(max_length=50)
    capacity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['-term__start_date', 'course__code', 'group_name']
        constraints = [
            models.UniqueConstraint(fields=['course', 'term', 'group_name'], name='unique_offering_group'),
        ]

    def __str__(self):
        return f'{self.course.code} {self.group_name} ({self.term.name})'


class Enrollment(models.Model):
    offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='enrollments')
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['student__user__last_name', 'student__user__first_name']
        constraints = [
            models.UniqueConstraint(fields=['offering', 'student'], name='unique_enrollment'),
        ]

    def __str__(self):
        return f'{self.student} in {self.offering}'

    def clean(self):
        if self._state.adding and self.offering_id and self.offering.enrollments.count() >= self.offering.capacity:
            raise ValidationError('This offering is full.')
