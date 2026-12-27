from django.urls import path
from .views import RiderLocationUpdateAPIView

urlpatterns = [
    path(
        '<int:pk>/location/',
        RiderLocationUpdateAPIView.as_view(),
        name='rider-location-update'
    ),
]