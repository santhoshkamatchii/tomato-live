from rest_framework import serializers
from django.db import transaction
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'menu_item',
            'quantity',
            'price',
        ]
        read_only_fields = ['id', 'price']


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'idempotency_key',
            'customer',
            'restaurant',
            'items',
            'status',
            'total',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'customer',
            'status',
            'total',
            'created_at',
        ]

    def create(self, validated_data):
        items_data = validated_data.pop('items')

        with transaction.atomic():

            order = Order.objects.create(
                total=0,
                **validated_data
            )

            total = 0

            for item_data in items_data:

                menu_item = item_data['menu_item']
                quantity = item_data['quantity']

                if menu_item.restaurant_id != order.restaurant_id:
                    raise serializers.ValidationError(
                        "Menu item does not belong to this restaurant."
                    )

                if not menu_item.is_available:
                    raise serializers.ValidationError(
                        "This menu item is unavailable."
                    )

                price = menu_item.price

                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=quantity,
                    price=price
                )

                total += price * quantity

            order.total = total
            order.save(update_fields=['total'])

        return order

    def validate_status(self, value):

        allowed_statuses = [
            Order.Status.PLACED,
            Order.Status.ACCEPTED,
            Order.Status.READY,
            Order.Status.PICKED_UP,
            Order.Status.DELIVERED,
            Order.Status.CANCELLED,
        ]

        if value not in allowed_statuses:
            raise serializers.ValidationError(
                "Invalid order status."
            )

        return value