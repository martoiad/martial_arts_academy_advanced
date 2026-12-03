from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    EXPERIENCE_CHOICES = (
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    )

    training_experience = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        blank=True,
        default='',
    )