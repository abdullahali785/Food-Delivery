import unittest
from decimal import Decimal

from delivery.domain.money import Money, total


class MoneyTest(unittest.TestCase):
    def test_of_is_exact(self):
        self.assertEqual(Money.of("0.10").cents + Money.of("0.20").cents, 30)
        self.assertEqual(Money.of(19.99).cents, 1999)

    def test_times_rounds_half_up(self):
        self.assertEqual(Money(1005).times(Decimal("0.5")).cents, 503)

    def test_display(self):
        self.assertEqual(str(Money(1234)), "$12.34")
        self.assertEqual(str(Money(-5)), "-$0.05")

    def test_currency_mismatch(self):
        with self.assertRaises(ValueError):
            Money(100, "USD") + Money(100, "EUR")

    def test_total_of_nothing_is_zero(self):
        self.assertTrue(total([]).is_zero())


if __name__ == "__main__":
    unittest.main()
