from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from . models import Student


@receiver(post_save, sender=Student)
def send_email(sender, instance, created, **kwargs):
    if created:
        send_mail(
            "Welcome",
            "Your account has been created",
            settings.EMAIL_HOST_USER,
            [instance.email],
        ) 