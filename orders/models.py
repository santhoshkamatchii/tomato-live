from django.db import models
from django.conf import settings
from restaurants.models import Restaurant


class Order(models.Model):

    class Status(models.TextChoices):
        PLACED = "PLACED", "Placed"
        ACCEPTED = "ACCEPTED", "Accepted"
        READY = "READY", "Ready"
        PICKED_UP = "PICKED_UP", "Picked Up"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"

    # Prevent duplicate orders using an idempotency key
    idempotency_key = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders"
    )

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="orders"
    )

    assigned_rider = models.ForeignKey(
        "riders.Rider",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_orders"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLACED
    )

    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} - {self.status}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    menu_item = models.ForeignKey(
        "restaurants.Menu",
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.menu_item.name} x {self.quantity}"
