from django.conf import settings
from django.db import models


class MartialArt(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )

    description = models.TextField()

    image = models.ImageField(
        upload_to='martial_arts/',
        null=True,
        blank=True,
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='owned_martial_arts',
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.name