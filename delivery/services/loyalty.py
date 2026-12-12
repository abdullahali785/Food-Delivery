"""Loyalty points: customers earn points on delivered orders and spend them at checkout."""
from delivery.db.connection import Database
from delivery.domain.models import Customer, Order
from delivery.domain.money import Money
from delivery.integrations.sms import SmsClient

POINTS_PER_DOLLAR = 5
POINT_VALUE = 0.01            # dollars per point
PROMOS = {"WELCOME10": 0.10, "LUNCH15": 0.15, "VIP20": 0.20}

_balances: dict = {}


class LoyaltyService:
    def __init__(self, db: Database, sms: SmsClient):
        self.db = db
        self.sms = sms

    def points_for(self, order: Order) -> int:
        if order.quote is None:
            return 0
        return int(order.quote.total.cents / 100 * POINTS_PER_DOLLAR)

    def balance(self, customer_id: int) -> int:
        if customer_id not in _balances:
            row = self.db.query_one(
                "SELECT COALESCE(SUM(points), 0) AS points FROM loyalty_ledger WHERE customer_id = ?", (customer_id,))
            _balances[customer_id] = row["points"]
        return _balances[customer_id]

    def earn(self, order: Order) -> int:
        points = self.points_for(order)
        if points:
            self.db.execute("INSERT INTO loyalty_ledger (customer_id, order_id, points) VALUES (?, ?, ?)",
                            (order.customer_id, order.id, points))
            _balances[order.customer_id] = self.balance(order.customer_id) + points
        return points

    def checkout_discount(self, customer_id: int, subtotal: Money, promo_code=None, use_points: int = 0) -> Money:
        """Money off at checkout: the promo code first, then any points the customer chose to spend."""
        rate = PROMOS.get((promo_code or "").strip().upper(), 0)
        promo = min(subtotal.cents / 100 * rate, 15.0)
        points = min(use_points, self.balance(customer_id))
        return Money.of(round(promo + points * POINT_VALUE, 2))

    def send_balance_text(self, customer: Customer) -> None:
        points = self.balance(customer.id)
        worth = points * POINT_VALUE
        if points >= 1000:
            text = f"Hi {customer.name.split()[0]}! You have {points} points (${worth:.2f}). Treat yourself tonight?"
        else:
            text = f"You have {points} points (${worth:.2f}). {1000 - points} more for a free delivery!"
        self.sms.send(customer.phone, text)
