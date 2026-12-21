from django.db import models


class Profile(models.Model):
    name = models.CharField(max_length=25)
    age = models.PositiveIntegerField()
    email = models.EmailField(unique=True)
    address = models.CharField(max_length=255)
    image = models.ImageField(upload_to="users_image/", blank=True, null=True)
