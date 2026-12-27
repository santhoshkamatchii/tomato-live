from django.urls import path
from .views import OrderTrackingAPIView

urlpatterns = [
    path(
        'orders/<int:order_id>/track/',
        OrderTrackingAPIView.as_view(),
        name='order-tracking'
    ),
]