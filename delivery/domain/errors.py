"""Errors the services raise; the API layer turns them into HTTP status codes."""


class DomainError(Exception):
    status = 400


class NotFound(DomainError):
    status = 404


class InvalidOrder(DomainError):
    status = 422


class RestaurantClosed(DomainError):
    status = 409


class PaymentFailed(DomainError):
    status = 402


class NoCourierAvailable(DomainError):
    status = 503
