"""Settings, read once from the environment with safe defaults for local runs."""
import os
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Settings:
    db_path: str = ":memory:"
    tax_rate: Decimal = Decimal("0.0825")
    service_fee_rate: Decimal = Decimal("0.05")
    base_delivery_fee: str = "2.49"
    per_km_fee: str = "0.60"
    free_delivery_over: str = "35.00"
    max_delivery_km: float = 12.0
    sms_sender: str = "DELIVERY"


def load_settings(env=os.environ) -> Settings:
    return Settings(
        db_path=env.get("DELIVERY_DB", ":memory:"),
        tax_rate=Decimal(env.get("DELIVERY_TAX_RATE", "0.0825")),
        service_fee_rate=Decimal(env.get("DELIVERY_SERVICE_FEE_RATE", "0.05")),
        base_delivery_fee=env.get("DELIVERY_BASE_FEE", "2.49"),
        per_km_fee=env.get("DELIVERY_PER_KM_FEE", "0.60"),
        free_delivery_over=env.get("DELIVERY_FREE_OVER", "35.00"),
        max_delivery_km=float(env.get("DELIVERY_MAX_KM", "12")),
        sms_sender=env.get("DELIVERY_SMS_SENDER", "DELIVERY"),
    )
