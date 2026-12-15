from .models import Notification


def notify(recipients, title, body='', url=''):
    Notification.objects.bulk_create([
        Notification(recipient=recipient, title=title, body=body, url=url) for recipient in recipients
    ])
