# Working on this codebase

These rules apply to people and to coding agents alike.

1. All money is `delivery.domain.money.Money` (integer cents). Never use float for prices, fees or discounts.
2. Pricing rules (promo codes, fees, tax) live only in `delivery/services/pricing.py`. Other code asks `PricingService`.
3. Handlers in `delivery/api` parse the request, call one service, and shape the response. No business rules there.
4. Services get their dependencies through the constructor; only `delivery/bootstrap.py` builds objects.
5. Talk to the database only through a repository in `delivery/repositories`.
6. No module-level mutable state in services: it leaks between requests and tests.
