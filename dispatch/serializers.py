
from rest_framework import serializers
from .models import DeliveryOffer


class DeliveryOfferSerializer(serializers.ModelSerializer):

    order_id = serializers.IntegerField(
        source='order.id',
        read_only=True
    )

    class Meta:
        model = DeliveryOffer
        fields = [
            'id',
            'order_id',
            'status',
            'expires_at',
            'created_at',
        ]
        read_only_fields = fields


class AcceptDeliveryOfferResponseSerializer(serializers.Serializer):

    message = serializers.CharField()
    offer_id = serializers.IntegerField()
    order_id = serializers.IntegerField()
    rider_id = serializers.IntegerField()
    status = serializers.CharField()
