
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound
from drf_spectacular.utils import extend_schema

from orders.models import Order


class OrderTrackingAPIView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={
            200: {
                "type": "object",
                "properties": {
                    "order_id": {"type": "integer"},
                    "status": {"type": "string"},
                    "rider": {
                        "type": "object",
                        "nullable": True
                    },
                    "updated_at": {"type": "string"},
                }
            }
        }
    )
    def get(self, request, order_id):

        order = Order.objects.filter(
            id=order_id,
            customer=request.user
        ).select_related(
            "assigned_rider",
            "assigned_rider__user"
        ).first()

        if order is None:
            raise NotFound("Order not found.")

        rider_data = None

        if order.assigned_rider:
            rider = order.assigned_rider

            rider_data = {
                "rider_id": rider.id,
                "username": rider.user.username,
                "latitude": rider.current_latitude,
                "longitude": rider.current_longitude,
                "is_online": rider.is_online,
                "last_location_update": rider.last_location_update,
            }

        return Response({
            "order_id": order.id,
            "status": order.status,
            "rider": rider_data,
            "updated_at": order.updated_at,
        })
