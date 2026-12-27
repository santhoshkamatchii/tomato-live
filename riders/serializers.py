from rest_framework import serializers
from .models import RiderLocation


class RiderLocationSerializer(serializers.ModelSerializer):

    class Meta:
        model = RiderLocation
        fields = [
            'id',
            'rider',
            'latitude',
            'longitude',
            'recorded_at',
        ]

        read_only_fields = [
            'id',
            'rider',
            'recorded_at',
        ]

    def validate_latitude(self, value):
        if not -90 <= value <= 90:
            raise serializers.ValidationError(
                "Latitude must be between -90 and 90."
            )
        return value

    def validate_longitude(self, value):
        if not -180 <= value <= 180:
            raise serializers.ValidationError(
                "Longitude must be between -180 and 180."
            )
        return value