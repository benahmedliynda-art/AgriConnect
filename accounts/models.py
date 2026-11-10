
from django.db import models
from django.contrib.auth.models import AbstractUser


class Utilisateur(AbstractUser):

    class Role(models.TextChoices):
        AGRICULTEUR = 'AGRICULTEUR', 'Agriculteur'
        INGENIEUR = 'INGENIEUR', 'Ingénieur agricole'
        ADMIN = 'ADMIN', 'Administrateur'

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.AGRICULTEUR
    )

    def __str__(self):
        return f"{self.username} - {self.role}"

