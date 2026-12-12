"""Money as integer cents, so totals never pick up float rounding errors."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True, order=True)
class Money:
    cents: int
    currency: str = "USD"

    @classmethod
    def of(cls, amount, currency: str = "USD") -> "Money":
        """Money.of("12.50") or Money.of(12.5). Strings are exact; floats go through str()."""
        value = Decimal(str(amount)) * 100
        return cls(int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)), currency)

    @classmethod
    def zero(cls, currency: str = "USD") -> "Money":
        return cls(0, currency)

    def _same(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError(f"currency mismatch: {self.currency} vs {other.currency}")

    def __add__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.cents + other.cents, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.cents - other.cents, self.currency)

    def times(self, factor) -> "Money":
        """Multiply by a quantity or a rate, rounding half up to the cent."""
        value = Decimal(self.cents) * Decimal(str(factor))
        return Money(int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)), self.currency)

    def min(self, other: "Money") -> "Money":
        self._same(other)
        return self if self.cents <= other.cents else other

    def is_zero(self) -> bool:
        return self.cents == 0

    def __str__(self) -> str:
        sign = "-" if self.cents < 0 else ""
        return f"{sign}${abs(self.cents) // 100}.{abs(self.cents) % 100:02d}"


def total(amounts) -> Money:
    """Sum an iterable of Money (zero for an empty one)."""
    result = Money.zero()
    for amount in amounts:
        result = result + amount
    return result
