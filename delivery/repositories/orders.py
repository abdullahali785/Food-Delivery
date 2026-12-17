from datetime import datetime

from delivery.domain.models import Order, OrderLine, OrderStatus, Quote
from delivery.domain.money import Money
from delivery.repositories.base import Repository
from delivery.services.pricing import PricingService


class OrderRepository(Repository):
    table = "orders"

    def _lines(self, order_id: int) -> list[OrderLine]:
        rows = self.db.query("SELECT * FROM order_lines WHERE order_id = ?", (order_id,))
        return [OrderLine(r["item_id"], r["name"], Money(r["unit_price_cents"]), r["quantity"]) for r in rows]

    def _to_order(self, row) -> Order:
        quote = None
        if row["subtotal_cents"] is not None:
            quote = Quote(Money(row["subtotal_cents"]), Money(row["discount_cents"]), Money(row["delivery_fee_cents"]),
                          Money(row["service_fee_cents"]), Money(row["tax_cents"]), Money(row["tip_cents"]))
        return Order(row["id"], row["customer_id"], row["restaurant_id"], self._lines(row["id"]),
                     OrderStatus(row["status"]), row["promo_code"], row["courier_id"], quote,
                     datetime.fromisoformat(row["created_at"]))

    def add(self, order: Order) -> Order:
        q = order.quote
        with self.db.transaction() as conn:
            cur = conn.execute(
                "INSERT INTO orders (customer_id, restaurant_id, status, promo_code, subtotal_cents, discount_cents,"
                " delivery_fee_cents, service_fee_cents, tax_cents, tip_cents, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (order.customer_id, order.restaurant_id, order.status.value, order.promo_code,
                 q.subtotal.cents, q.discount.cents, q.delivery_fee.cents, q.service_fee.cents, q.tax.cents,
                 q.tip.cents, order.created_at.isoformat()),
            )
            order.id = cur.lastrowid
            conn.executemany(
                "INSERT INTO order_lines (order_id, item_id, name, unit_price_cents, quantity) VALUES (?, ?, ?, ?, ?)",
                [(order.id, l.item_id, l.name, l.unit_price.cents, l.quantity) for l in order.lines],
            )
        return order

    def get(self, order_id: int) -> Order:
        return self._to_order(self._one("SELECT * FROM orders WHERE id = ?", (order_id,), "order"))

    def set_status(self, order_id: int, status: OrderStatus) -> None:
        self.db.execute("UPDATE orders SET status = ? WHERE id = ?", (status.value, order_id))

    def assign_courier(self, order_id: int, courier_id: int) -> None:
        self.db.execute("UPDATE orders SET courier_id = ? WHERE id = ?", (courier_id, order_id))

    def for_customer(self, customer_id: int) -> list[Order]:
        rows = self.db.query("SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC", (customer_id,))
        return [self._to_order(r) for r in rows]

    def active(self) -> list[Order]:
        rows = self.db.query("SELECT * FROM orders WHERE status NOT IN ('delivered', 'cancelled') ORDER BY created_at")
        return [self._to_order(r) for r in rows]

    def refresh_totals(self, order_id: int, pricing: PricingService, distance_km: float) -> Quote:
        """Recompute and store an order's totals, e.g. after a line was removed."""
        order = self.get(order_id)
        quote = pricing.quote(order.lines, distance_km, order.promo_code, order.quote.tip if order.quote else None)
        self.db.execute(
            "UPDATE orders SET subtotal_cents = ?, discount_cents = ?, delivery_fee_cents = ?, service_fee_cents = ?,"
            " tax_cents = ? WHERE id = ?",
            (quote.subtotal.cents, quote.discount.cents, quote.delivery_fee.cents, quote.service_fee.cents,
             quote.tax.cents, order_id),
        )
        return quote
