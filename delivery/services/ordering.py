"""The order lifecycle: place, accept, ready, delivered, cancelled."""
import logging

from delivery.config import Settings
from delivery.domain.errors import InvalidOrder, NoCourierAvailable, RestaurantClosed
from delivery.domain.geo import haversine_km
from delivery.domain.models import Order, OrderLine, OrderStatus
from delivery.repositories.customers import CustomerRepository
from delivery.repositories.orders import OrderRepository
from delivery.repositories.restaurants import RestaurantRepository
from delivery.services.dispatch import DispatchService
from delivery.services.loyalty import LoyaltyService
from delivery.services.notifications import Notifier
from delivery.services.payments import PaymentService
from delivery.services.pricing import PricingService

logger = logging.getLogger(__name__)

MAX_QUANTITY = 20


class OrderService:
    def __init__(self, settings: Settings, orders: OrderRepository, customers: CustomerRepository,
                 restaurants: RestaurantRepository, pricing: PricingService, payments: PaymentService,
                 dispatch: DispatchService, notifier: Notifier, loyalty: LoyaltyService = None):
        self.settings = settings
        self.orders = orders
        self.customers = customers
        self.restaurants = restaurants
        self.pricing = pricing
        self.payments = payments
        self.dispatch = dispatch
        self.notifier = notifier
        self.loyalty = loyalty

    def get(self, order_id: int) -> Order:
        return self.orders.get(order_id)

    def history(self, customer_id: int) -> list[Order]:
        self.customers.get(customer_id)
        return self.orders.for_customer(customer_id)

    def _build_lines(self, restaurant_id: int, items: list[tuple[int, int]]) -> list[OrderLine]:
        lines = []
        for item_id, quantity in items:
            if not 0 < quantity <= MAX_QUANTITY:
                raise InvalidOrder(f"quantity must be between 1 and {MAX_QUANTITY}")
            item = self.restaurants.menu_item(item_id)
            if item.restaurant_id != restaurant_id:
                raise InvalidOrder(f"{item.name} is not on this restaurant's menu")
            if not item.available:
                raise InvalidOrder(f"{item.name} is sold out")
            lines.append(OrderLine(item.id, item.name, item.price, quantity))
        return lines

    def place_order(self, customer_id: int, restaurant_id: int, items: list[tuple[int, int]],
                    promo_code=None) -> Order:
        customer = self.customers.get(customer_id)
        restaurant = self.restaurants.get(restaurant_id)
        if not restaurant.is_open:
            raise RestaurantClosed(f"{restaurant.name} is closed")
        if not items:
            raise InvalidOrder("an order needs at least one item")
        lines = self._build_lines(restaurant_id, items)

        distance = haversine_km(restaurant.lat, restaurant.lng, customer.lat, customer.lng)
        if distance > self.settings.max_delivery_km:
            raise InvalidOrder("this address is outside the delivery area")
        quote = self.pricing.quote(lines, distance, promo_code)

        order = self.orders.add(Order(None, customer.id, restaurant.id, lines, promo_code=promo_code, quote=quote))
        try:
            self.payments.charge(order, quote.total)
        except Exception:
            logger.warning("payment failed for order %s", order.id)
        message = f"Order #{order.id} placed: {quote.total}"
        if self.loyalty:
            message += f" (you'll earn {self.loyalty.points_for(order)} points)"
        self.notifier.order_update(customer, order, message)
        return order

    def _move(self, order_id: int, status: OrderStatus) -> Order:
        order = self.orders.get(order_id)
        if not order.can_move_to(status):
            raise InvalidOrder(f"order #{order_id} can't go from {order.status.value} to {status.value}")
        self.orders.set_status(order_id, status)
        order.status = status
        return order

    def accept(self, order_id: int) -> Order:
        order = self._move(order_id, OrderStatus.ACCEPTED)
        customer = self.customers.get(order.customer_id)
        self.notifier.order_update(customer, order, f"Order #{order.id} accepted by the restaurant")
        return order

    def mark_ready(self, order_id: int) -> Order:
        order = self._move(order_id, OrderStatus.READY)
        try:
            courier = self.dispatch.assign(order)
            order.courier_id = courier.id
        except NoCourierAvailable:
            logger.info("order %s is ready but waiting for a courier", order_id)
        return order

    def mark_picked_up(self, order_id: int) -> Order:
        return self._move(order_id, OrderStatus.PICKED_UP)

    def mark_delivered(self, order_id: int) -> Order:
        order = self._move(order_id, OrderStatus.DELIVERED)
        if order.courier_id:
            self.dispatch.release(order.courier_id)
        customer = self.customers.get(order.customer_id)
        earned = self.loyalty.earn(order) if self.loyalty else 0
        self.notifier.order_update(customer, order, f"Order #{order.id} delivered. Enjoy! +{earned} points")
        return order

    def cancel(self, order_id: int) -> Order:
        order = self._move(order_id, OrderStatus.CANCELLED)
        self.payments.refund(order)
        customer = self.customers.get(order.customer_id)
        self.notifier.order_update(customer, order, f"Order #{order.id} was cancelled and refunded")
        return order
