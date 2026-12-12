"""What an order costs: subtotal, promo discount, delivery and service fees, tax."""
from decimal import Decimal

from delivery.config import Settings
from delivery.domain.errors import InvalidOrder
from delivery.domain.models import OrderLine, Quote
from delivery.domain.money import Money, total

PROMO_CODES = {
    "WELCOME10": Decimal("0.10"),
    "LUNCH15": Decimal("0.15"),
    "VIP20": Decimal("0.20"),
}
MAX_PROMO_DISCOUNT = Money.of("15.00")


class PricingService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base_fee = Money.of(settings.base_delivery_fee)
        self.per_km_fee = Money.of(settings.per_km_fee)
        self.free_over = Money.of(settings.free_delivery_over)

    def subtotal(self, lines: list[OrderLine]) -> Money:
        return total(line.amount for line in lines)

    def promo_discount(self, subtotal: Money, code) -> Money:
        """Percentage off the subtotal for a known code, capped at MAX_PROMO_DISCOUNT."""
        rate = PROMO_CODES.get((code or "").strip().upper())
        if rate is None:
            return Money.zero()
        return subtotal.times(rate).min(MAX_PROMO_DISCOUNT)

    def delivery_fee(self, subtotal: Money, distance_km: float) -> Money:
        if subtotal >= self.free_over:
            return Money.zero()
        return self.base_fee + self.per_km_fee.times(round(distance_km, 1))

    def service_fee(self, subtotal: Money) -> Money:
        return subtotal.times(self.settings.service_fee_rate)

    def tax(self, taxable: Money) -> Money:
        return taxable.times(self.settings.tax_rate)

    def tip(self, subtotal: Money, tip=None) -> Money:
        """The courier's tip. Not taxed. More than the subtotal is almost always a typo, so it's refused."""
        if tip is None:
            return Money.zero()
        if tip.cents < 0:
            raise InvalidOrder("a tip can't be negative")
        if tip > subtotal:
            raise InvalidOrder("the tip is larger than the order; please check the amount")
        return tip

    def quote(self, lines: list[OrderLine], distance_km: float, promo_code=None, tip=None) -> Quote:
        subtotal = self.subtotal(lines)
        discount = self.promo_discount(subtotal, promo_code)
        delivery = self.delivery_fee(subtotal, distance_km)
        service = self.service_fee(subtotal)
        tax = self.tax(subtotal - discount + service)
        return Quote(subtotal, discount, delivery, service, tax, self.tip(subtotal, tip))
