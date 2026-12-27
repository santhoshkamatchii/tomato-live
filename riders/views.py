from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone

from .models import Rider, RiderLocation
from .serializers import RiderLocationSerializer


class RiderLocationUpdateAPIView(generics.CreateAPIView):

    serializer_class = RiderLocationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        try:
            rider = self.request.user.rider_profile
        except Rider.DoesNotExist:
            raise PermissionDenied(
                "Only registered riders can update their location."
            )

        latitude = serializer.validated_data['latitude']
        longitude = serializer.validated_data['longitude']

        # Update the rider's latest location
        rider.current_latitude = latitude
        rider.current_longitude = longitude
        rider.last_location_update = timezone.now()
        rider.is_online = True

        rider.save(update_fields=[
            'current_latitude',
            'current_longitude',
            'last_location_update',
            'is_online',
        ])

        # Save location history
        serializer.save(rider=rider)
