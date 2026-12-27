
from django.urls import path

from .views import (
    RiderOffersListAPIView,
    AcceptDeliveryOfferAPIView,
)

urlpatterns = [
    path(
        'riders/<int:rider_id>/offers/',
        RiderOffersListAPIView.as_view(),
        name='rider-offers-list'
    ),
    path(
        'riders/<int:rider_id>/offers/<int:offer_id>/accept/',
        AcceptDeliveryOfferAPIView.as_view(),
        name='accept-delivery-offer'
    ),
]
