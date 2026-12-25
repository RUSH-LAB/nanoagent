# Inventory (Claw-Eval's inventory service): spec

Connector: https://github.com/claw-eval/claw-eval at `5680b8b1` (MIT, LICENSE kept), tools and schemas copied from `tasks/T020_inventory_check/task.yaml`, behaviour from `mock_services/inventory/server.py`. No product's connector.

## Tools: 3 of 3
`inventory_list_products`, `inventory_get_product`, `inventory_create_order`. (Some Claw-Eval tasks call the first two `inventory_list_items` and `inventory_get_item`: same service.)

## Rules
| Rule | Source |
|---|---|
| Unknown product: `{"error": ...}` as an ordinary result; list filtered by category; an order changes no stock | server.py |
| Order needs a known product, 1 to 1,000,000 units, a supplier of some product | ours; the service answers everything with success |
| No supplier given: the product's own. Order id = highest + 1 | ours; the service leaves it null and has no id |
| Products show `on_order`, get_product the open `orders`, prices a `currency` | ours |
| Unknown category refused with the categories | ours; the service answers an empty list |

## Data
```json
{"company": "Harbor Office Supply", "currency": "USD",
 "products": [{"product_id": "SKU-001", "name": "A4 paper", "category": "Paper", "unit": "box", "current_stock": 12, "min_stock_threshold": 30,
               "unit_cost": 21.5, "supplier": "Paper & Co.", "lead_time_days": 4, "daily_avg_sales": 3.5, "notes": "5 reams a box"}],
 "orders": [{"order_id": "PO-0041", "product_id": "SKU-001", "quantity": 10, "supplier": "Paper & Co.", "timestamp": "2026-12-20T09:00:00+00:00", "expected_date": "2026-12-28"}]}
```
Optional in a product: unit_cost, selling_price, supplier, lead_time_days, daily_avg_sales, location, last_restock_date, notes. `orders` are those not yet received. Claw-Eval's `unit_price` is `unit_cost` or `selling_price` here, since it meant either; its `status` is left out, since it repeats the stock.
