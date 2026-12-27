from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Restaurant, Menu
from .serializers import RestaurantSerializer, MenuSerializer   


class RestaurantListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = RestaurantSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Restaurant.objects.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class MenuListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = MenuSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Menu.objects.filter(
            restaurant_id=self.kwargs['restaurant_id']
        )
