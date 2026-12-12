from typing import Optional

from delivery.domain.models import Payment
from delivery.domain.money import Money
from delivery.repositories.base import Repository


class PaymentRepository(Repository):
    table = "payments"

    @staticmethod
    def _to_payment(row) -> Payment:
        return Payment(row["id"], row["order_id"], Money(row["amount_cents"]), row["status"], row["provider_ref"])

    def add(self, payment: Payment) -> Payment:
        payment.id = self.db.execute(
            "INSERT INTO payments (order_id, amount_cents, status, provider_ref) VALUES (?, ?, ?, ?)",
            (payment.order_id, payment.amount.cents, payment.status, payment.provider_ref),
        )
        return payment

    def for_order(self, order_id: int) -> Optional[Payment]:
        row = self.db.query_one("SELECT * FROM payments WHERE order_id = ? ORDER BY id DESC", (order_id,))
        return self._to_payment(row) if row else None

    def set_status(self, payment_id: int, status: str, provider_ref: Optional[str] = None) -> None:
        self.db.execute("UPDATE payments SET status = ?, provider_ref = COALESCE(?, provider_ref) WHERE id = ?",
                        (status, provider_ref, payment_id))
