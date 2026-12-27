from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Order
from .serializers import OrderSerializer


class OrderListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user)

    def create(self, request, *args, **kwargs):

        # Get the idempotency key from request headers
        idempotency_key = request.headers.get('Idempotency-Key')

        if not idempotency_key:
            raise ValidationError({
                'error': 'Idempotency-Key header is required.'
            })

        # Check whether this customer already created
        # an order using the same key
        existing_order = Order.objects.filter(
            customer=request.user,
            idempotency_key=idempotency_key
        ).first()

        if existing_order:
            serializer = self.get_serializer(existing_order)

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(
            customer=request.user,
            idempotency_key=idempotency_key
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class OrderDetailAPIView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user)


class OrderStatusUpdateAPIView(generics.UpdateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['post']

    def get_queryset(self):
        user = self.request.user

        if user.is_staff or user.role == "ADMIN":
            return Order.objects.all()

        return Order.objects.filter(
            restaurant__owner=user
        )

    def post(self, request, *args, **kwargs):
        order = self.get_object()

        current_status = order.status
        new_status = request.data.get('status')

        allowed_transitions = {
            'PLACED': ['ACCEPTED', 'CANCELLED'],
            'ACCEPTED': ['READY', 'CANCELLED'],
            'READY': ['PICKED_UP'],
            'PICKED_UP': ['DELIVERED'],
            'DELIVERED': [],
            'CANCELLED': [],
        }

        if new_status not in allowed_transitions.get(current_status, []):
            raise ValidationError({
                'status': 'This status transition is not allowed.'
            })

        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])

        return Response({
            'id': order.id,
            'status': order.status,
            'message': 'Order status updated successfully.'
        })
