from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator

AVATAR_MAX_BYTES = 2 * 1024 * 1024

validate_avatar_extension = FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])

validate_phone = RegexValidator(
    r'^\+?[0-9 ()-]{7,20}$',
    'Enter a valid phone number.',
)


def validate_avatar_size(file):
    if file.size > AVATAR_MAX_BYTES:
        raise ValidationError('Avatar must be 2 MB or smaller.')
