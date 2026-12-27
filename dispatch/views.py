
from django.db import transaction
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from riders.models import Rider
from orders.models import Order
from .models import DeliveryOffer
from .serializers import (
    DeliveryOfferSerializer,
    AcceptDeliveryOfferResponseSerializer,
)


class RiderOffersListAPIView(generics.ListAPIView):

    serializer_class = DeliveryOfferSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        try:
            rider = self.request.user.rider_profile
        except Rider.DoesNotExist:
            raise PermissionDenied(
                "Only registered riders can view delivery offers."
            )

        return DeliveryOffer.objects.filter(
            rider=rider
        ).order_by('-created_at')


class AcceptDeliveryOfferAPIView(APIView):

    permission_classes = [IsAuthenticated]
    serializer_class = AcceptDeliveryOfferResponseSerializer

    @extend_schema(
        request=None,
        responses={
            200: AcceptDeliveryOfferResponseSerializer,
            400: dict,
            403: dict,
        }
    )
    def post(self, request, rider_id, offer_id):

        try:
            rider = request.user.rider_profile
        except Rider.DoesNotExist:
            raise PermissionDenied(
                "Only registered riders can accept offers."
            )

        if rider.id != rider_id:
            raise PermissionDenied(
                "You cannot accept another rider's offer."
            )

        with transaction.atomic():

            rider = Rider.objects.select_for_update().get(
                id=rider.id
            )

            offer = DeliveryOffer.objects.select_for_update().filter(
                id=offer_id,
                rider=rider
            ).first()

            if offer is None:
                raise ValidationError("Delivery offer not found.")

            if offer.status != DeliveryOffer.Status.PENDING:
                raise ValidationError(
                    "This offer is no longer pending."
                )

            if offer.expires_at <= timezone.now():
                offer.status = DeliveryOffer.Status.EXPIRED
                offer.save(update_fields=['status'])
                raise ValidationError(
                    "This delivery offer has expired."
                )

            order = Order.objects.select_for_update().get(
                id=offer.order_id
            )

            if order.assigned_rider_id is not None:
                raise ValidationError(
                    "This order is already assigned."
                )

            if order.status != Order.Status.PLACED:
                raise ValidationError(
                    "This order cannot be assigned."
                )

            active_orders = Order.objects.filter(
                assigned_rider=rider
            ).exclude(
                status__in=[
                    Order.Status.DELIVERED,
                    Order.Status.CANCELLED,
                ]
            ).count()

            if active_orders >= rider.capacity:
                raise ValidationError(
                    "Rider has reached maximum delivery capacity."
                )

            offer.status = DeliveryOffer.Status.ACCEPTED
            offer.save(update_fields=['status'])

            order.assigned_rider = rider
            order.save(
                update_fields=['assigned_rider', 'updated_at']
            )

        return Response({
            "message": "Delivery offer accepted successfully.",
            "offer_id": offer.id,
            "order_id": order.id,
            "rider_id": rider.id,
            "status": offer.status
        }, status=status.HTTP_200_OK)
