
import math
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from riders.models import Rider
from orders.models import Order
from .models import DeliveryOffer


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two geographical points in kilometers.
    Uses the Haversine formula.
    """

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def dispatch_order(order_id, radius_km=5):

    with transaction.atomic():

        order = Order.objects.select_for_update().get(
            id=order_id
        )

        if order.status != Order.Status.PLACED:
            return None

        if order.assigned_rider_id is not None:
            return None

        restaurant = order.restaurant

        riders = Rider.objects.filter(
            is_online=True,
            is_available=True,
            last_location_update__gte=timezone.now() - timedelta(seconds=60),
            current_latitude__isnull=False,
            current_longitude__isnull=False,
        )

        candidates = []

        for rider in riders:

            active_orders = Order.objects.filter(
                assigned_rider=rider
            ).exclude(
                status__in=[
                    Order.Status.DELIVERED,
                    Order.Status.CANCELLED,
                ]
            ).count()

            if active_orders >= rider.capacity:
                continue

            already_offered = DeliveryOffer.objects.filter(
                order=order,
                rider=rider
            ).exists()

            if already_offered:
                continue

            distance = calculate_distance(
                restaurant.latitude,
                restaurant.longitude,
                rider.current_latitude,
                rider.current_longitude
            )

            if distance <= radius_km:
                candidates.append((distance, rider))

        if not candidates:
            return None

        candidates.sort(key=lambda item: item[0])

        nearest_rider = candidates[0][1]

        offer = DeliveryOffer.objects.create(
            order=order,
            rider=nearest_rider,
            expires_at=timezone.now() + timedelta(seconds=30)
        )

        return offer

    
def expire_delivery_offer(offer_id):

    with transaction.atomic():

        offer = DeliveryOffer.objects.select_for_update().filter(
            id=offer_id
        ).first()

        if offer is None:
            return False

        if offer.status != DeliveryOffer.Status.PENDING:
            return False

        if offer.expires_at > timezone.now():
            return False

        offer.status = DeliveryOffer.Status.EXPIRED
        offer.save(update_fields=['status'])

        return True

    
def expire_and_dispatch_next(offer_id):

    offer = DeliveryOffer.objects.filter(
        id=offer_id
    ).first()

    if offer is None:
        return None

    order_id = offer.order_id

    expired = expire_delivery_offer(offer_id)

    if not expired:
        return None

    next_offer = dispatch_order(order_id)

    return next_offer



