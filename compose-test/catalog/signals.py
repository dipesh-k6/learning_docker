from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.core.cache import cache
from .constants import CACHE_KEY
from .models import Service

@receiver([post_save, post_delete], sender=Service)
def clear_service_cache(sender, **kwargs):
    cache.delete(CACHE_KEY)

    print("signal: services cache cleared")