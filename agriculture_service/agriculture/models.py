
from django.db import models


class Farmer(models.Model):
    user_id = models.PositiveBigIntegerField(
        unique=True,
        null=True,
        blank=True
    )
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Engineer(models.Model):
    user_id = models.PositiveBigIntegerField(
        unique=True,
        null=True,
        blank=True
    )
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Farm(models.Model):
    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.CASCADE,
        related_name='farms'
    )
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    area = models.FloatField()

    def __str__(self):
        return self.name


class Specialty(models.Model):
    engineer = models.ForeignKey(
        Engineer,
        on_delete=models.CASCADE,
        related_name='specialties'
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name
