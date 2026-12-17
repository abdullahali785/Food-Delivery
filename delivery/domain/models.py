"""The things the service works with: customers, restaurants, menus, orders, couriers."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from delivery.domain.money import Money, total


class OrderStatus(str, Enum):
    PLACED = "placed"
    ACCEPTED = "accepted"
    READY = "ready"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# which status may follow which
TRANSITIONS = {
    OrderStatus.PLACED: {OrderStatus.ACCEPTED, OrderStatus.CANCELLED},
    OrderStatus.ACCEPTED: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.PICKED_UP},
    OrderStatus.PICKED_UP: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


@dataclass
class Customer:
    id: int
    name: str
    phone: str
    email: str
    address: str
    lat: float
    lng: float


@dataclass
class Restaurant:
    id: int
    name: str
    lat: float
    lng: float
    is_open: bool = True
    prep_minutes: int = 15


@dataclass
class MenuItem:
    id: int
    restaurant_id: int
    name: str
    price: Money
    available: bool = True


@dataclass
class OrderLine:
    item_id: int
    name: str
    unit_price: Money
    quantity: int

    @property
    def amount(self) -> Money:
        return self.unit_price.times(self.quantity)


@dataclass
class Quote:
    subtotal: Money
    discount: Money
    delivery_fee: Money
    service_fee: Money
    tax: Money
    tip: Money = Money(0)

    @property
    def total(self) -> Money:
        return total([self.subtotal, self.delivery_fee, self.service_fee, self.tax, self.tip]) - self.discount


@dataclass
class Order:
    id: Optional[int]
    customer_id: int
    restaurant_id: int
    lines: list[OrderLine]
    status: OrderStatus = OrderStatus.PLACED
    promo_code: Optional[str] = None
    courier_id: Optional[int] = None
    quote: Optional[Quote] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def can_move_to(self, status: OrderStatus) -> bool:
        return status in TRANSITIONS[self.status]


@dataclass
class Courier:
    id: int
    name: str
    phone: str
    vehicle: str
    lat: float
    lng: float
    active: bool = True
    current_order_id: Optional[int] = None


@dataclass
class Payment:
    id: Optional[int]
    order_id: int
    amount: Money
    status: str = "pending"
    provider_ref: Optional[str] = None
