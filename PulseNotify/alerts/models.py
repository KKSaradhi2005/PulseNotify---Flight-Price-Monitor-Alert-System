import uuid

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('USER', 'User'),
        ('ADMIN', 'Admin'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER'
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    def __str__(self):
        return self.user.username


class PriceAlert(models.Model):

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('triggered', 'Triggered'),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='alerts'
    )

    origin = models.CharField(
        max_length=10
    )

    destination = models.CharField(
        max_length=10
    )

    threshold_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.origin}-{self.destination} "
            f"- {self.threshold_price}"
        )
class NotificationLog(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    alert = models.ForeignKey(
        PriceAlert,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    triggered_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    message = models.TextField()

    notified_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.message