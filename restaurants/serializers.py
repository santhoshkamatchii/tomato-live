from rest_framework import serializers
from .models import Restaurant, Menu


class RestaurantSerializer(serializers.ModelSerializer):

    class Meta:
        model = Restaurant
        fields = [
            'id',
            'owner',
            'name',
            'address',
            'latitude',
            'longitude',
            'is_open',
            'created_at',
        ]
        read_only_fields = ['id', 'owner', 'created_at']

class MenuSerializer(serializers.ModelSerializer):

    class Meta:
        model = Menu
        fields = [
            'id',
            'restaurant',
            'name',
            'description',
            'price',
            'is_available',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']