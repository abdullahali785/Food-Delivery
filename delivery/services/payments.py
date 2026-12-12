"""Charging and refunding orders through the payment gateway."""
from delivery.domain.errors import PaymentFailed
from delivery.domain.models import Order, Payment
from delivery.domain.money import Money
from delivery.integrations.payment_gateway import FakeGateway, GatewayError
from delivery.repositories.payments import PaymentRepository


class PaymentService:
    def __init__(self, gateway: FakeGateway, payments: PaymentRepository):
        self.gateway = gateway
        self.payments = payments

    def charge(self, order: Order, amount: Money) -> Payment:
        payment = self.payments.add(Payment(None, order.id, amount))
        try:
            ref = self.gateway.charge(amount.cents, reference=f"order-{order.id}")
        except GatewayError as exc:
            self.payments.set_status(payment.id, "failed")
            raise PaymentFailed(str(exc)) from exc
        self.payments.set_status(payment.id, "captured", ref)
        payment.status, payment.provider_ref = "captured", ref
        return payment

    def refund(self, order: Order) -> None:
        payment = self.payments.for_order(order.id)
        if payment is None or payment.status != "captured":
            return
        self.gateway.refund(payment.provider_ref, payment.amount.cents)
        self.payments.set_status(payment.id, "refunded")
