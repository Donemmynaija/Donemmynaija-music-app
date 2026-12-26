from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Donemmynaija_Profile


@receiver(post_save, sender=User)
def Donemmynaija_create_user_profile(sender, instance, created, **kwargs):
    if created:
        Donemmynaija_Profile.objects.get_or_create(
            Donemmynaija_user=instance,
            defaults={"Donemmynaija_display_name": instance.username},
        )