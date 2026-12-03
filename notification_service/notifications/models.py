from django.db import models


class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('response', 'New Response'),
        ('appointment', 'Appointment'),
        ('reminder', 'Reminder'),
        ('general', 'General'),
    ]

    user_id = models.BigIntegerField()

    title = models.CharField(max_length=200)
    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='general'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification {self.id} - User {self.user_id}"
