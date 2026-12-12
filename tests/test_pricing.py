import unittest

from delivery.config import Settings
from delivery.domain.models import OrderLine
from delivery.domain.money import Money
from delivery.services.pricing import PricingService


def lines(*amounts):
    return [OrderLine(i, f"item {i}", Money.of(a), 1) for i, a in enumerate(amounts)]


class PricingTest(unittest.TestCase):
    def setUp(self):
        self.pricing = PricingService(Settings())

    def test_promo_is_capped(self):
        self.assertEqual(self.pricing.promo_discount(Money.of("200"), "vip20"), Money.of("15.00"))

    def test_unknown_promo_is_zero(self):
        self.assertTrue(self.pricing.promo_discount(Money.of("50"), "NOPE").is_zero())

    def test_free_delivery_over_threshold(self):
        self.assertTrue(self.pricing.delivery_fee(Money.of("35.00"), 5.0).is_zero())
        self.assertEqual(self.pricing.delivery_fee(Money.of("20.00"), 2.0), Money.of("3.69"))

    def test_quote_adds_up(self):
        q = self.pricing.quote(lines("10.00", "5.00"), 1.0, "IL", "WELCOME10")
        self.assertEqual(q.subtotal, Money.of("15.00"))
        self.assertEqual(q.discount, Money.of("1.50"))
        self.assertEqual(q.total, q.subtotal - q.discount + q.delivery_fee + q.service_fee + q.tax)

    def test_chicago_tax(self):
        q = self.pricing.quote(lines("20.00"), 1.0, "IL-CHI")
        self.assertEqual(q.tax, Money.of("2.15"))


if __name__ == "__main__":
    unittest.main()
