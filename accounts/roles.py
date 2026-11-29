from django.db import models


class Role(models.TextChoices):
    ADMIN = 'admin', 'Administrator'
    INSTRUCTOR = 'instructor', 'Instructor'
    STUDENT = 'student', 'Student'
