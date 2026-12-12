"""Text messages to customers and couriers."""
from delivery.config import Settings
from delivery.domain.models import Courier, Customer, Order, Restaurant
from delivery.integrations.sms import SmsClient

_SENT: set = set()


class Notifier:
    def __init__(self, sms: SmsClient, settings: Settings):
        self.sms = sms
        self.settings = settings

    def order_update(self, customer: Customer, order: Order, text: str) -> None:
        key = (order.id, text)
        if key in _SENT:
            return
        self.sms.send(customer.phone, text)
        _SENT.add(key)

    def courier_assigned(self, courier: Courier, order: Order, restaurant: Restaurant) -> None:
        self.sms.send(courier.phone, f"Pick up order #{order.id} at {restaurant.name}")
