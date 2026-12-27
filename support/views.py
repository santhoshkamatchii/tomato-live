
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound

from drf_spectacular.utils import extend_schema

from orders.models import Order
from .models import SupportConversation


class SupportAskAPIView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "integer"},
                    "question": {"type": "string"},
                },
                "required": ["order_id", "question"],
            }
        },
        responses={
            200: {
                "type": "object",
                "properties": {
                    "conversation_id": {"type": "integer"},
                    "order_id": {"type": "integer"},
                    "answer": {"type": "string"},
                },
            },
            400: dict,
            404: dict,
        },
    )
    def post(self, request):

        order_id = request.data.get("order_id")
        question = request.data.get("question")

        if not order_id or not question:
            return Response(
                {"error": "order_id and question are required."},
                status=400
            )

        order = Order.objects.filter(
            id=order_id,
            customer=request.user
        ).select_related(
            "restaurant",
            "assigned_rider"
        ).first()

        if order is None:
            raise NotFound("Order not found.")

        answer = (
            f"Your order #{order.id} is currently {order.status}. "
            f"It was placed at {order.created_at}. "
            f"Restaurant: {order.restaurant.name}. "
        )

        if order.assigned_rider:
            answer += (
                "Your rider is assigned. "
                f"Rider online status: "
                f"{order.assigned_rider.is_online}. "
            )
        else:
            answer += "A rider has not yet been assigned. "

        conversation = SupportConversation.objects.create(
            user=request.user,
            order=order,
            question=question,
            answer=answer
        )

        return Response({
            "conversation_id": conversation.id,
            "order_id": order.id,
            "answer": answer
        })
