
import hashlib
import hmac
import json
import time

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from drf_spectacular.utils import extend_schema

from orders.models import Order
from .models import Payment, PaymentWebhookEvent


class PaymentWebhookAPIView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "type": {"type": "string"},
                    "data": {
                        "type": "object",
                        "properties": {
                            "order_id": {"type": "integer"},
                            "amount": {"type": "number"},
                        },
                        "required": ["order_id", "amount"]
                    }
                },
                "required": ["id", "type", "data"]
            }
        },
        responses={
            200: dict,
            400: dict,
            401: dict,
            404: dict
        }
    )
    def post(self, request):

        signature_header = request.headers.get("X-Signature", "")

        try:
            parts = dict(
                item.split("=", 1)
                for item in signature_header.split(",")
            )
            signature_time = parts["t"]
            received_signature = parts["v1"]
        except (ValueError, KeyError):
            return Response(
                {"error": "Invalid signature format."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            event_time = int(signature_time)
        except ValueError:
            return Response(
                {"error": "Invalid signature timestamp."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if abs(time.time() - event_time) > 300:
            return Response(
                {"error": "Webhook signature has expired."},
                status=status.HTTP_400_BAD_REQUEST
            )

        secret = getattr(
            settings,
            "PAYMENT_WEBHOOK_SECRET",
            "whsec_aiopen_r2_test"
        )

        signed_payload = signature_time.encode() + b"." + request.body

        expected_signature = hmac.new(
            secret.encode(),
            signed_payload,
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(
            expected_signature,
            received_signature
        ):
            return Response(
                {"error": "Invalid webhook signature."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            data = json.loads(request.body)
            event_id = data["id"]
            event_type = data["type"]
            order_id = data["data"]["order_id"]
            amount = data["data"]["amount"]
        except (json.JSONDecodeError, KeyError, TypeError):
            return Response(
                {"error": "Invalid webhook payload."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if event_type != "payment.succeeded":
            return Response(
                {"message": "Event ignored."},
                status=status.HTTP_200_OK
            )

        try:
            with transaction.atomic():

                event, created = PaymentWebhookEvent.objects.get_or_create(
                    event_id=event_id,
                    defaults={
                        "event_type": event_type,
                        "processed": False,
                    }
                )

                if not created and event.processed:
                    return Response(
                        {"message": "Event already processed."},
                        status=status.HTTP_200_OK
                    )

                order = Order.objects.select_for_update().get(
                    id=order_id
                )

                if order.total != amount:
                    return Response(
                        {"error": "Payment amount does not match order total."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                payment = Payment.objects.filter(
                    order=order
                ).first()

                if payment is None:
                    payment = Payment.objects.create(
                        order=order,
                        amount=amount,
                        status=Payment.Status.SUCCESS,
                        transaction_id=event_id
                    )
                else:
                    payment.amount = amount
                    payment.status = Payment.Status.SUCCESS
                    payment.transaction_id = event_id
                    payment.save()

                event.processed = True
                event.save(update_fields=["processed"])

        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "message": "Payment confirmed successfully.",
                "order_id": order_id,
                "payment_status": Payment.Status.SUCCESS,
            },
            status=status.HTTP_200_OK
        )
