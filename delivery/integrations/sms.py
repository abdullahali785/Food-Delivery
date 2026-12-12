"""A stand-in SMS provider: records messages instead of sending them."""
from dataclasses import dataclass, field


@dataclass
class SmsClient:
    sender: str = "DELIVERY"
    outbox: list = field(default_factory=list)

    def send(self, to: str, text: str) -> None:
        if not to.startswith("+"):
            raise ValueError(f"phone number must be in E.164 form: {to}")
        self.outbox.append((self.sender, to, text[:320]))
