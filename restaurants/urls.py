from django.urls import path
from .views import (
    RestaurantListCreateAPIView,
    MenuListCreateAPIView,
)

urlpatterns = [
    path(
        '',
        RestaurantListCreateAPIView.as_view(),
        name='restaurant-list-create'
    ),
    path(
        '<int:restaurant_id>/menu/',
        MenuListCreateAPIView.as_view(),
        name='menu-list-create'
    ),
]