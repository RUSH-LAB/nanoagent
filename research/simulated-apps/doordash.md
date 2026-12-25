# Specification: the simulated DoorDash app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-doordash`, `apps/doordash/`.

## Connector

**momenabdelkarim/doordash-cli-mcp** at `dc7b6dc7` (version 0.1.0, 17 December 2026, MIT, LICENSE kept), with its two opt-ins on (address changes, order submit). It gives DoorDash's own command-line tool, `dd-cli` 0.2.5 (doordash-oss/doordash-cli `3157ef48`, 361 stars, waitlist only, no licence), one MCP tool per command. DoorDash has no public MCP server.

| Candidate | Licence | Why not |
|---|---|---|
| DTap's server `09416d38` | Apache-2.0 | no menu options, no scheduling, one flat menu item per line |
| ashah360/doordash-mcp `b51dba31` | none in a file (README says MIT) | no scheduling, pickup or promo codes; asks for the password |
| shivanished/doordash-mcp `046b2ade` | MIT | the same `dd-cli`, looser schemas, a raw command tool |

None of the licensed ones has users to speak of; this one is the newest and follows the official tool most closely.

## Tools: 27 of 30

`dd_search_restaurants, dd_find_nearby_stores, dd_store_details, dd_get_menu, dd_restaurant_item_details, dd_find_items, dd_item_details, dd_promo_list, dd_address_list, dd_payment_method_list, dd_cart_list, dd_cart_show, dd_cart_add_items, dd_cart_update_item, dd_cart_remove_item, dd_cart_delete, dd_promo_apply, dd_promo_remove, dd_order_preview, dd_order_history, dd_order_status, dd_order_receipt, dd_order_reorder, dd_address_find, dd_address_add, dd_address_set, dd_order_submit`

Left out: `dd_order_checkout_url` (a person finishes in a browser, so no order results), `dd_build_grocery_list` (`dd_find_items` does it), `dd_server_info`. The server's `instructions` too: they send the agent to the checkout link.
Refused by name: Priority (Express) delivery. Not simulated: the long distance fee.
DTap has, and dd-cli lacks: cancelling an order, review texts, editing or deleting an address, joining DashPass.

## Rules and sources

| Rule | Source |
|---|---|
| One open cart per store; adding appends; reorder makes a new cart, items may drop silently; updating a line removes it and adds it again; preview before submit, with the same choices and the approved total; tip 0 to $20, 0 for pickup | the connector |
| Age-restricted items cannot be ordered by an agent | dd-cli skills, dd-quick-order |
| Service fee, maybe a minimum; delivery fee fixed per store; tax | help.doordash.com, what-fees-do-i-pay |
| Small order fee exists | Consumer Terms 12(e) |
| DashPass, from the store's minimum: $0 delivery, a lower service fee | what-is-dashpass; what-fees-do-i-pay |
| Codes: case sensitive, once per account even if the order is cancelled, one per order, minimum on the subtotal | issue-applying-promo |
| A discount is off the subtotal only, not fees, tax or tip | offer-terms-conditions |
| Pickup has no delivery fee | about.doordash.com, pickup-now-available-via-doordash |

DoorDash publishes no rates, so each store in the data gives its own.

## Data a case supplies

Money in whole cents. The docstring of `app.py` tells every field.

```json
{"time_zone": "America/Chicago",
 "user": {"name": "Maria Lopez", "email": "maria@example.com", "dashpass": true},
 "addresses": [{"id": "801", "address": "5601 Kirby Dr, Houston, TX 77005", "label": "Home", "latitude": 29.72, "longitude": -95.418}],
 "default_address_id": "801",
 "cards": [{"id": "pm-1", "brand": "Visa", "last4": "4242", "exp_month": 8, "exp_year": 2029}], "default_card_id": "pm-1",
 "stores": [{"id": "90210", "menu_id": "55001", "name": "Kirby Thai", "vertical": "restaurant", "cuisines": ["Thai"], "address": "...", "latitude": 29.73, "longitude": -95.42,
   "time_zone": "America/Chicago", "hours": {"mon": [["11:00", "22:00"]]}, "delivery_minutes": [25, 35], "price_tier": 2, "rating": 4.7, "rating_count": 830, "offers_pickup": true, "tax_percent": 8.25,
   "delivery": {"miles": 6, "fee": 299, "service_percent": 15, "service_minimum": 300, "small_order": {"below": 1200, "fee": 200}, "dashpass": {"minimum": 1200, "service_percent": 5}},
   "items": [{"id": "7001", "name": "Pad Thai", "section": "Noodles", "price": 1495,
     "extras": [{"id": "e1", "name": "Protein", "min": 1, "max": 1, "options": [{"id": "o1", "name": "Tofu", "price": 0}, {"id": "o2", "name": "Shrimp", "price": 300}]}]}]}]}
```

## Not documented, and our choice

- The service fee is a percentage; it and tax are on the subtotal before a discount, one tax rate a store; each rounded to the cent, halves up. Pickup has no fees at all.
- "Now" is midnight in the account's time zone, when most stores are closed: a closed store takes only a scheduled order, for a time within its hours, from any later time, even a minute ahead, up to 5 days ahead. When it next opens later than that, the app says it cannot be ordered from.
- A code's dates are those of ordering, not of delivery.
- An address is found by its street's name; a number, direction or kind of street given must be its own.
- An optional argument left empty counts as not given.
- An order goes to the account's default address at that moment.
- Adding several items is all or nothing.
- The answers' exact fields: only a few are published. Prices are shown as text ("$14.95"), totals also in cents.
