"""Tiny request/response helpers shared by the handlers (framework-agnostic)."""
import functools
import logging

from delivery.domain.errors import DomainError

logger = logging.getLogger(__name__)

Response = tuple[int, dict]


def ok(body: dict, status: int = 200) -> Response:
    return status, body


def handler(fn):
    """Turn domain errors into status codes, and bad input into 400s."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs) -> Response:
        try:
            return fn(*args, **kwargs)
        except DomainError as exc:
            return exc.status, {"error": str(exc)}
        except (KeyError, TypeError, ValueError) as exc:
            return 400, {"error": f"bad request: {exc}"}
    return wrapper


def require(body: dict, *fields: str) -> list:
    missing = [f for f in fields if f not in body]
    if missing:
        raise KeyError(", ".join(missing))
    return [body[f] for f in fields]
