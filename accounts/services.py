import secrets
from smtplib import SMTPException

from django.contrib.auth.forms import PasswordResetForm


def create_account(user):
    user.set_password(secrets.token_urlsafe(32))
    user.save()
    return user


def send_setup_link(user, request):
    form = PasswordResetForm({'email': user.email})
    form.is_valid()
    try:
        form.save(
            request=request,
            use_https=request.is_secure(),
            email_template_name='accounts/security/setup_email.txt',
            subject_template_name='accounts/security/setup_subject.txt',
        )
    except (SMTPException, OSError):
        return False
    return True
