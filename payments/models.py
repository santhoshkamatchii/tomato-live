from django.db import models
from orders.models import Order


class Payment(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    transaction_id = models.CharField(
        max_length=150,
        unique=True,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order {self.order.id} - {self.status}"

class PaymentWebhookEvent(models.Model):
    event_id = models.CharField(
        max_length=150,
        unique=True
    )

    event_type = models.CharField(max_length=100)

    processed = models.BooleanField(default=False)

    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.event_id