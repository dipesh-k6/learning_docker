from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from django.db import transaction
from .models import Profile


@receiver(post_delete, sender=Profile)
def delete_profile_image(sender, instance, **kwargs):
    if instance.image:
        image = instance.image
        transaction.on_commit(lambda: image.delete(save=False))


@receiver(pre_save, sender=Profile)
def detect_image_change(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_profile = Profile.objects.get(pk=instance.pk)
    except Profile.DoesNotExist:
        return

    if instance.image != old_profile.image:
        if old_profile.image:
            old_image = old_profile.image
            transaction.on_commit(lambda: old_image.delete(save=False))
