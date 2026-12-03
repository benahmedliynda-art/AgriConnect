
from django.db import models


class Demand(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]

    farmer_id = models.IntegerField()
    engineer_id = models.IntegerField(null=True, blank=True)

    title = models.CharField(max_length=200)
    description = models.TextField()

    image = models.ImageField(
        upload_to='demands/',
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    