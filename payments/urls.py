
from django.urls import path
from .views import PaymentWebhookAPIView

urlpatterns = [
    path(
        "webhook/",
        PaymentWebhookAPIView.as_view(),
        name="payment-webhook"
    ),
]

