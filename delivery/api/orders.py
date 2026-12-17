"""Order endpoints for the customer app and the restaurant tablet."""
from delivery.api.http import Response, handler, ok, require
from delivery.api.serializers import order_json
from delivery.domain.money import Money
from delivery.services.ordering import OrderService


class OrderHandlers:
    def __init__(self, service: OrderService):
        self.service = service

    @handler
    def place(self, body: dict) -> Response:
        customer_id, restaurant_id, items = require(body, "customer_id", "restaurant_id", "items")
        pairs = [(int(i["item_id"]), int(i.get("quantity", 1))) for i in items]
        tip = Money.of(body["tip"]) if body.get("tip") is not None else None
        order = self.service.place_order(int(customer_id), int(restaurant_id), pairs, body.get("promo_code"), tip)
        return ok(order_json(order), 201)

    @handler
    def get(self, order_id: int) -> Response:
        return ok(order_json(self.service.get(order_id)))

    @handler
    def history(self, customer_id: int) -> Response:
        return ok({"orders": [order_json(o) for o in self.service.history(customer_id)]})

    @handler
    def accept(self, order_id: int) -> Response:
        return ok(order_json(self.service.accept(order_id)))

    @handler
    def ready(self, order_id: int) -> Response:
        return ok(order_json(self.service.mark_ready(order_id)))

    @handler
    def delivered(self, order_id: int) -> Response:
        return ok(order_json(self.service.mark_delivered(order_id)))

    @handler
    def cancel(self, order_id: int) -> Response:
        return ok(order_json(self.service.cancel(order_id)))
