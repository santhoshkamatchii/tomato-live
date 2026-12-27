
from django.db import models
from orders.models import Order
from riders.models import Rider


class DeliveryOffer(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        EXPIRED = "EXPIRED", "Expired"

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="delivery_offers"
    )

    rider = models.ForeignKey(
        Rider,
        on_delete=models.CASCADE,
        related_name="delivery_offers"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Offer for Order {self.order.id} - {self.status}"
