from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=25, unique=True)

    def __str__(self):
        return self.name

class Items(models.Model):
    name = models.CharField(max_length=50, unique=True)
    category = models.ForeignKey(to=Category, on_delete=models.CASCADE, related_name='items')

    def __str__(self):
        return self.name
