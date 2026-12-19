# Requirements and API contract

## Business requirements

| ID | Requirement / acceptance rule |
| --- | --- |
| R01 | Valid demo credentials return a bearer token. Invalid credentials return HTTP 401; malformed login JSON returns HTTP 400. |
| R02 | The catalog lists products and supports case-insensitive substring search by name. No matches return an empty list. Missing product IDs return 404. Prices and stocks are non-negative integers. |
| R03 | Cart operations require authentication. Quantity must be an integer from 1 through available stock inclusive. A PUT replaces the quantity for that product, not adds to it. Invalid requests cannot change cart state. |
| R04 | Authenticated checkout rejects an empty cart; otherwise, it creates one order with the calculated total, stores order lines, decrements stock and clears the cart in a transaction. A repeat empty-cart submission cannot create another order. |
| R05 | Authenticated order retrieval returns the persisted order status, total and lines. Unknown orders return 404 and unauthenticated requests return 401. |

All prices and totals are integer VND. The local fixture represents a single demo shopper.

## Endpoint contract

| Method | Endpoint | Auth | Success | Error conditions |
| --- | --- | --- | --- | --- |
| POST | /auth/login | No | 200 token | 400 INVALID_BODY; 401 INVALID_CREDENTIALS |
| GET | /products | No | 200 items array | — |
| GET | /products?q=keyboard | No | 200 matching items | — |
| GET | /products/{id} | No | 200 product | 404 PRODUCT_NOT_FOUND |
| GET | /cart | Yes | 200 items + total | 401 UNAUTHORIZED |
| PUT | /cart/items/{id} | Yes | 200 updated cart | 400 INVALID_QUANTITY; 401 UNAUTHORIZED; 404 PRODUCT_NOT_FOUND; 409 INSUFFICIENT_STOCK |
| POST | /checkout | Yes | 201 order id, total, status | 401 UNAUTHORIZED; 409 EMPTY_CART or INSUFFICIENT_STOCK |
| GET | /orders/{id} | Yes | 200 order + lines | 401 UNAUTHORIZED; 404 ORDER_NOT_FOUND |

## Seed data

| Product ID | Name | Price (VND) | Initial stock |
| --- | --- | ---: | ---: |
| 101 | Mechanical Keyboard | 490,000 | 5 |
| 102 | Wireless Mouse | 250,000 | 3 |
| 103 | USB Cable | 90,000 | 0 |

Demo credentials: qa@example.test / demo123 (synthetic; local use only).

Final purchase: 3 keyboards and 1 mouse, total 1,720,000 VND. Expected remaining stocks: 2, 2, 0 respectively.
