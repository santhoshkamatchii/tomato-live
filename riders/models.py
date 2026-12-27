from django.db import models
from django.conf import settings


class Rider(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rider_profile"
    )

    is_available = models.BooleanField(default=True)
    is_online = models.BooleanField(default=False)
    capacity = models.PositiveIntegerField(default=2)
    current_latitude = models.FloatField(null=True, blank=True)
    current_longitude = models.FloatField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class RiderLocation(models.Model):
    rider = models.ForeignKey(
        Rider,
        on_delete=models.CASCADE,
        related_name="location_history"
    )

    latitude = models.FloatField()
    longitude = models.FloatField()

    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rider.user.username} - {self.recorded_at}"
