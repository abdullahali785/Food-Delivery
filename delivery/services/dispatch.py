"""Matching ready orders with the nearest free courier."""
import math
from datetime import datetime, timedelta, timezone

from delivery.domain.errors import NoCourierAvailable
from delivery.domain.geo import eta_minutes
from delivery.domain.models import Courier, Customer, Order, OrderStatus, Restaurant
from delivery.repositories.couriers import CourierRepository
from delivery.repositories.orders import OrderRepository
from delivery.repositories.restaurants import RestaurantRepository
from delivery.services.notifications import Notifier
import delivery.services.ordering as ordering


class DispatchService:
    def __init__(self, couriers: CourierRepository, orders: OrderRepository,
                 restaurants: RestaurantRepository, notifier: Notifier):
        self.couriers = couriers
        self.orders = orders
        self.restaurants = restaurants
        self.notifier = notifier

    @staticmethod
    def _distance_km(lat1, lng1, lat2, lng2) -> float:
        r = 6371.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp, dl = math.radians(lat2 - lat1), math.radians(lng2 - lng1)
        h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * r * math.asin(math.sqrt(h))

    def nearest_courier(self, restaurant: Restaurant) -> Courier:
        free = self.couriers.available()
        if not free:
            raise NoCourierAvailable("no courier is free right now")
        return min(free, key=lambda c: self._distance_km(c.lat, c.lng, restaurant.lat, restaurant.lng))

    def assign(self, order: Order) -> Courier:
        restaurant = self.restaurants.get(order.restaurant_id)
        courier = self.nearest_courier(restaurant)
        self.orders.assign_courier(order.id, courier.id)
        self.couriers.set_current_order(courier.id, order.id)
        self.notifier.courier_assigned(courier, order, restaurant)
        return courier

    def stale_ready_orders(self, now=None) -> list[Order]:
        """Ready orders still waiting for a courier after the ordering timeout."""
        now = now or datetime.now(timezone.utc)
        cutoff = now - timedelta(minutes=ordering.READY_TIMEOUT_MINUTES)
        return [o for o in self.orders.active()
                if o.status == OrderStatus.READY and o.courier_id is None and o.created_at < cutoff]

    def retry_stale(self, now=None) -> list[int]:
        """Try again to find couriers for orders that waited too long; returns the ids assigned."""
        assigned = []
        for order in self.stale_ready_orders(now):
            try:
                self.assign(order)
                assigned.append(order.id)
            except NoCourierAvailable:
                break
        return assigned

    def release(self, courier_id: int) -> None:
        self.couriers.set_current_order(courier_id, None)

    def eta(self, courier: Courier, restaurant: Restaurant, customer: Customer) -> int:
        """Minutes until the customer has the food: to the restaurant, then to the customer."""
        to_restaurant = self._distance_km(courier.lat, courier.lng, restaurant.lat, restaurant.lng)
        to_customer = self._distance_km(restaurant.lat, restaurant.lng, customer.lat, customer.lng)
        return eta_minutes(to_restaurant, courier.vehicle) + eta_minutes(to_customer, courier.vehicle)
