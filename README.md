# Food Delivery

The backend of a small food delivery service: restaurants and menus, orders from checkout to doorstep,
courier dispatch, payments and text-message updates.

Standard library only (Python 3.10+). SQLite in memory by default.

## Layout

| Package | What lives there |
|---|---|
| `delivery/api` | Request handlers for the customer app, restaurant tablet and courier app |
| `delivery/services` | Business rules: ordering, pricing, dispatch, payments, notifications |
| `delivery/repositories` | Data access, one repository per table |
| `delivery/db` | SQLite connection, schema, sample data |
| `delivery/domain` | Money, models, geo maths, errors (used by every layer) |
| `delivery/integrations` | Payment gateway and SMS clients |
| `delivery/bootstrap.py` | Builds everything and maps routes to handlers |

Layer rules are in `.architecture-review.yml`; team conventions in `AGENTS.md`.

## Run the tests

```sh
python -m unittest discover -s tests -t .
```

## About this repository

This is a demo project for [ArchReview](https://github.com/abdullahali785/archreview), an AI reviewer for
architecture problems in Python pull requests. Some design problems in it are intentional; the pull requests
show what ArchReview says about them.

