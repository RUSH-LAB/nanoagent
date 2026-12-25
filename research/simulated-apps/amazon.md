# Specification: the simulated Amazon app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-amazon`, `apps/amazon/`.

## Connector

**rigwild/mcp-server-amazon**, https://github.com/rigwild/mcp-server-amazon at `eb8ff666` (25 July 2026, MIT, 68 stars, LICENSE kept). Amazon has no connector for shoppers.

| Candidate | Licence, stars | Why not |
|---|---|---|
| Fewsats/amazon-mcp `c13da56` | none, 81 | search and pay by a payment token; no cart |
| madebydia/amazon-mcp-server `b165503` | MIT, 22 | search and cart only |
| alexdlaird/amazon-orders-mcp `36c46a6` | MIT, 12 | reads orders only |
| mikeharty/amazon-shopping-mcp `028ccdb` | MIT, 1 | every call needs account ids, revisions, polling and a person's approval on a web page |
| reduck-ai/amazon-shopping-mcp `af9f26a` | none, 0 | cart, checkout, cancel; no search |

**No connector found has returns, wish lists or writing reviews**, which AppWorld's Amazon needs. rigwild's has no quantity either, no choice at checkout, and only pretends to buy. So the app has its 8 tools, copied exactly, and **11 of our own**, which are no real connector's. `connector.json` was listed by its locked MCP SDK 1.16.0.

## Tools: 19

| From rigwild (8 of 8) | Ours (11) |
|---|---|
| `search-products`, `get-product-details`, `get-cart-content`, `add-to-cart` (one unit a call), `remove-from-cart`, `clear-cart`, `get-orders-history`, `perform-purchase` | `set-cart-quantity`, `review-checkout`, `get-order-details`, `cancel-order`, `return-item`, `get-product-reviews`, `write-review`, `get-wish-lists`, `create-wish-list`, `add-to-wish-list`, `remove-from-wish-list` |

`perform-purchase` takes no arguments, so `review-checkout` keeps the address, card and delivery option chosen for it.

Left out: Subscribe & Save, coupons, quantity discounts, gift cards, adding addresses or cards, saving for later, replacements and exchanges, same-day delivery, Alaska, Hawaii, Puerto Rico, other countries, images.

## Rules and sources

Help pages are `amazon.com/gp/help/customer/display.html?nodeId=<id>`. That address answers a script with an empty page; the same pages were read at `digprjsurvey.amazon.com/csad/help/node/<id>`.

| Rule | Source |
|---|---|
| Returns: 30 days from delivery, Apple 15, others by item, some never | GKM69DUUYKQWKWX7 |
| Bought 1 Nov to 31 Dec 2026: through 31 Jan 2027, Apple through 15 Jan | GKM69DUUYKQWKWX7 |
| Refund once the item is received | GKM69DUUYKQWKWX7, GKQNFKFK5CF3C54B |
| Cancel before the shipping process; a seller's own shipment within 30 minutes, later the seller approves | GSL37WQTJZUYA9QE |
| Prime: One-Day, Two-Day, Standard (4-5 business days) free | GRPQFCNVUDYCBG24 |
| Without Prime: free from $35 shipped by Amazon, 5 to 8 days | aboutamazon.com/news/retail/amazon-free-delivery (March 2025) |
| Sellers' own shipping: per single item, 4-14 business days | GFF7RJJ5K3KMFYU3 |
| Tax: state and local rate of the address, by type of item, generally on shipping too | 202036190 |
| Reviews: $50 spent by card in 12 months; 1 to 5 stars, text optional | GLHXEX85MENUE4XF, GL4WJF8BGV8VL6B8 |

## Data a case supplies

Money is in whole cents. The docstring of `app.py` tells every field.

```json
{"user": {"name": "Dana Reed", "email": "dana@example.com"}, "prime": true, "standard_shipping": 699,
 "addresses": [{"name": "Dana Reed", "line1": "418 Maple Ave", "city": "Houston", "state": "TX", "zip": "77005", "tax_rate": 8.25}],
 "cards": [{"brand": "Visa", "last4": "4242", "expires": "2028-05"}],
 "products": [
  {"asin": "B0MUG00001", "title": "World's Best Boss Mug, 11 oz", "price": 1499, "stock": 60, "rating": 4.6, "rating_count": 1234},
  {"asin": "B0MUG00002", "title": "Number One Boss Mug", "price": 899, "stock": 5, "seller": "MugWorks", "shipping": {"price": 449, "days": [4, 14]}}],
 "orders": [{"number": "113-1111111-1111111", "placed_on": "2026-11-20", "payment": "Visa ending in 4242",
   "address": {"name": "Dana Reed", "line1": "418 Maple Ave", "city": "Houston", "state": "TX", "zip": "77005"},
   "items": [{"asin": "B0MUG00001", "quantity": 3, "price": 1399, "tax": 347, "status": "delivered", "delivered_on": "2026-11-23"}]}],
 "wish_lists": [{"name": "Wish List", "asins": []}]}
```

## Not documented, and our choice

- The holiday return window is the same every year; Amazon publishes it only for each season.
- A business day is Monday to Friday, holidays too. Everything in stock ships today. The 5 to 8 days are business days.
- Amazon does not publish the shipping price without Prime below $35, so the case gives it.
- Tax is rounded half up per item and per shipping charge. Illinois' and Missouri's rule on where Amazon ships from is left out.
- One checkout makes one order. Cancelled items leave its total and return to stock.
- A return gives back price and tax, not shipping. No return fees. It must be sent by the end of the return window.
- The $50 count the totals of the orders in the data of the last 365 days, today's and returned ones too.
- A second review of a product replaces the first. A review never changes the product's rating, which Amazon weighs by a model it does not publish.
- A search shows at most 48 products: most words in the title first, then most words anywhere. A price in it ("under $50") is ignored. The history shows every order, with its returns.
- All that Amazon ships of one order has one speed, that of its slowest item; `review-checkout` names that item.
- A delivery option chosen at `review-checkout` is dropped, and the agent told, when the changed cart no longer has it.
- An address is found by words only it has: Ave or Avenue, TX or Texas.
- A limit per customer counts for one order.
