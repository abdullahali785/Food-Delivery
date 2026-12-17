"""Order endpoints for the customer app and the restaurant tablet."""
import sqlite3

from delivery.api.http import Response, handler, ok, require
from delivery.api.serializers import order_json
from delivery.services.ordering import OrderService


class OrderHandlers:
    def __init__(self, service: OrderService, db_path: str = ":memory:"):
        self.service = service
        self.db_path = db_path

    @handler
    def place(self, body: dict) -> Response:
        customer_id, restaurant_id, items = require(body, "customer_id", "restaurant_id", "items")
        pairs = [(int(i["item_id"]), int(i.get("quantity", 1))) for i in items]
        order = self.service.place_order(int(customer_id), int(restaurant_id), pairs, body.get("promo_code"))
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
    def refund_line(self, order_id: int, body: dict) -> Response:
        """Refund one line of an order (support tool: wrong or missing item)."""
        (item_id,) = require(body, "item_id")
        conn = sqlite3.connect(self.db_path)
        try:
            row = conn.execute("SELECT unit_price_cents, quantity FROM order_lines WHERE order_id = ? AND item_id = ?",
                               (order_id, int(item_id))).fetchone()
            if row is None:
                return 404, {"error": "no such line on this order"}
            amount = row[0] * row[1]
            conn.execute("DELETE FROM order_lines WHERE order_id = ? AND item_id = ?", (order_id, int(item_id)))
            conn.execute("UPDATE orders SET subtotal_cents = subtotal_cents - ? WHERE id = ?", (amount, order_id))
            conn.execute("UPDATE payments SET amount_cents = amount_cents - ?, status = 'partially_refunded'"
                         " WHERE order_id = ?", (amount, order_id))
            conn.commit()
        finally:
            conn.close()
        return ok({"order_id": order_id, "refunded_cents": amount})

    @handler
    def cancel(self, order_id: int) -> Response:
        return ok(order_json(self.service.cancel(order_id)))
