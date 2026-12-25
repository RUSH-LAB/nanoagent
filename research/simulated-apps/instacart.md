# Specification: the simulated Instacart app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-shopping`, `apps/instacart/`.

## Connector

**OpenTabs' Instacart plugin**, [`plugins/instacart`](https://github.com/opentabs-dev/opentabs/tree/de9200b1231cae419d1a437e410114a9e2fe8eca/plugins/instacart) at `de9200b1` (MIT, LICENSE kept; 1,057 stars). Names, descriptions and schemas are copied, with the prefix OpenTabs' server gives (`instacart__`). Its `tabId`, a browser tab, is left out.

| Candidate | Why not |
|---|---|
| Instacart's own server | its tools are shown to partners only ([docs](https://docs.instacart.com/mcp_servers/get-started/get-started-overview)) |
| Instacart's Developer Platform (Composio and others) | only makes links to a shopping list |
| [markswendsen-code/mcp-instacart](https://github.com/markswendsen-code/mcp-instacart/tree/6da8d682a9186e9c76d401bfdf578ce6d7455c2d) `6da8d682` | no licence file; adds "the first matching result" of a search, cannot remove one item or show orders. It can place an order |
| [open-supermarkets](https://github.com/abracadabra50/open-supermarkets) `a792fd6c` | MIT; for Instacart only search and basket, as one of 9 supermarkets |

## Tools: all 12

`get_current_user, list_addresses, get_location_context, search_products, get_product, list_active_carts, get_cart, update_cart_items, delete_cart, navigate_to_checkout, list_orders, get_order`

**No tool places an order**: the person chooses the time and pays. A case ends with the right carts.

## Rules

| Rule | Source |
|---|---|
| A cart for each store; delivery fees and minimums apply to each | [help page](https://buehlers.instacart.com/help/section/360008724892/360043425071) |
| `quantity` is the new quantity, 0 removes | the tool's description |
| The user pays in the browser | the tool's description |

## Data a case supplies

Money in whole cents; the docstring of `app.py` tells every field.

```json
{"user": {"id": "u1", "email": "dana@example.com", "first_name": "Dana", "last_name": "Reed", "customer_since": "2021-04"},
 "addresses": [{"id": "a1", "street_address": "6100 Main St", "city_state": "Houston, TX", "postal_code": "77005", "latitude": 29.7174, "longitude": -95.4018}],
 "address_id": "a1", "zone_id": "84",
 "shops": [{"id": "333", "retailer_id": "9", "retailer_name": "H-E-B", "delivery_minimum": 3500,
   "products": [{"id": "11", "name": "Bananas", "size": "sold by weight", "price": 58, "quantity_type": "lb", "regular_price": 69}]}],
 "carts": [{"id": "9001", "shop_id": "333", "updated_at": "2026-03-01T18:00:00", "items": [{"product_id": "11", "quantity": 3}]}],
 "orders": [{"id": "o1", "shop_id": "333", "retailer_name": "H-E-B", "status": "delivered", "created_at": "2026-02-20T09:15:00",
   "items": [{"product_id": "11", "name": "Bananas", "quantity": 2.35, "quantity_type": "lb", "price": 59}], "charges": {"Delivery fee": 399}, "total": 538}]}
```

## Not documented, and our choice

- The plugin's search gives only names, and its products no price, so nothing could be bought with it. Ours adds the item id, store, size, price and stock; carts and orders have prices, and an order its items.
- One call changes one store's cart. What is out of stock cannot be added. An emptied cart is deleted. At most 999 of one item.
- What is out of stock in a cart does not count in `estimated_subtotal`.
- A store's whole name narrows a search to that store; "stores" lists them, as does `get_location_context`, with their minimums. Equal hits keep the order of the data, so a case decides which of two plain matches comes first.
- An open order was made at most 30 days before the run's date.
