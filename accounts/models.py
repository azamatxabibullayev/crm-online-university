import uuid
from pathlib import Path

from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager
from .roles import Role
from .validators import validate_avatar_extension, validate_avatar_size, validate_phone


def avatar_path(instance, filename):
    return f'avatars/{uuid.uuid4().hex}{Path(filename).suffix.lower()}'


class User(AbstractUser):
    username = None
    email = models.EmailField('email address', unique=True)
    first_name = models.CharField('first name', max_length=150)
    last_name = models.CharField('last name', max_length=150)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    avatar = models.ImageField(
        upload_to=avatar_path,
        blank=True,
        validators=[validate_avatar_extension, validate_avatar_size],
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = UserManager()

    def clean(self):
        super().clean()
        self.email = self.email.lower()

    def __str__(self):
        return self.email
