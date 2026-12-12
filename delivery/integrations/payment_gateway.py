"""A stand-in for the card processor. Amounts are integer cents."""
import itertools


class GatewayError(Exception):
    pass


class FakeGateway:
    def __init__(self, decline_over_cents: int = 50_000):
        self.decline_over_cents = decline_over_cents
        self._ids = itertools.count(1)
        self.charges: dict[str, int] = {}

    def charge(self, amount_cents: int, reference: str) -> str:
        if amount_cents <= 0:
            raise GatewayError("amount must be positive")
        if amount_cents > self.decline_over_cents:
            raise GatewayError("card declined")
        ref = f"ch_{next(self._ids):06d}"
        self.charges[ref] = amount_cents
        return ref

    def refund(self, charge_ref: str, amount_cents: int) -> str:
        if self.charges.get(charge_ref, 0) < amount_cents:
            raise GatewayError("refund exceeds charge")
        self.charges[charge_ref] -= amount_cents
        return f"re_{next(self._ids):06d}"
