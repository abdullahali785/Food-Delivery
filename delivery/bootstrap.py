"""Builds the object graph once: settings -> database -> repositories -> services -> handlers."""
from dataclasses import dataclass, field
from typing import Callable, Optional

from delivery.api.couriers import CourierHandlers
from delivery.api.orders import OrderHandlers
from delivery.api.restaurants import RestaurantHandlers
from delivery.config import Settings, load_settings
from delivery.db.connection import Database, get_db
from delivery.db.schema import create_schema
from delivery.db.seed import seed
from delivery.integrations.payment_gateway import FakeGateway
from delivery.integrations.sms import SmsClient
from delivery.repositories.couriers import CourierRepository
from delivery.repositories.customers import CustomerRepository
from delivery.repositories.orders import OrderRepository
from delivery.repositories.payments import PaymentRepository
from delivery.repositories.restaurants import RestaurantRepository
from delivery.services.dispatch import DispatchService
from delivery.services.loyalty import LoyaltyService
from delivery.services.menus import MenuService
from delivery.services.notifications import Notifier
from delivery.services.ordering import OrderService
from delivery.services.payments import PaymentService
from delivery.services.pricing import PricingService
from delivery.services.reports import ReportService


@dataclass
class App:
    settings: Settings
    db: Database
    sms: SmsClient
    gateway: FakeGateway
    orders: OrderService
    reports: ReportService
    routes: dict[str, Callable] = field(default_factory=dict)


def build_app(settings: Optional[Settings] = None, db: Optional[Database] = None,
              with_sample_data: bool = False) -> App:
    settings = settings or load_settings()
    db = db or get_db(settings.db_path)
    create_schema(db)
    if with_sample_data:
        seed(db)

    sms, gateway = SmsClient(settings.sms_sender), FakeGateway()
    customers, restaurants = CustomerRepository(db), RestaurantRepository(db)
    orders_repo, couriers = OrderRepository(db), CourierRepository(db)

    notifier = Notifier(sms, settings)
    pricing = PricingService(settings)
    payments = PaymentService(gateway, PaymentRepository(db))
    dispatch = DispatchService(couriers, orders_repo, restaurants, notifier)
    loyalty = LoyaltyService(db, sms)
    orders = OrderService(settings, orders_repo, customers, restaurants, pricing, payments, dispatch, notifier,
                          loyalty)

    order_api = OrderHandlers(orders)
    restaurant_api = RestaurantHandlers(restaurants, MenuService(restaurants))
    courier_api = CourierHandlers(couriers, orders)
    routes = {
        "POST /orders": order_api.place,
        "GET /orders/{id}": order_api.get,
        "GET /customers/{id}/orders": order_api.history,
        "POST /orders/{id}/accept": order_api.accept,
        "POST /orders/{id}/ready": order_api.ready,
        "POST /orders/{id}/delivered": order_api.delivered,
        "POST /orders/{id}/cancel": order_api.cancel,
        "GET /restaurants": restaurant_api.list_open,
        "GET /restaurants/{id}/menu": restaurant_api.menu,
        "POST /menu-items/{id}/sold-out": restaurant_api.sold_out,
        "GET /couriers/{id}": courier_api.me,
        "POST /couriers/{id}/ping": courier_api.ping,
        "POST /couriers/{id}/orders/{order_id}/picked-up": courier_api.picked_up,
    }
    return App(settings, db, sms, gateway, orders, ReportService(orders_repo), routes)
