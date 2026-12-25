# Specification: the simulated OpenTable app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-shopping`, `apps/opentable/`.

## Connector

[chrischall/opentable-mcp](https://github.com/chrischall/opentable-mcp/tree/74463568b4bdfaeb0a8f49cb204405ee5ff5499e) at `74463568` (v1.5.1, MIT, LICENSE kept). OpenTable has no MCP server for diners. Texts are copied; left out are the health check and the arguments `view`, `database_region` and `confirmToken`. The real one asks the person to approve each booking, change and cancellation; here they always do.

## Tools: 15 of 16

`search_restaurants, get_restaurant, get_menu, list_favorites, add_favorite, remove_favorite, get_profile, list_reservations, find_slots, find_slots_many, book_preview, book, modify_preview, modify, cancel`, each with `opentable_` before it.

## Rules

OpenTable's help pages show nothing without a browser, so two rules rest on what a search engine quoted of them.

| Rule | Source |
|---|---|
| No new reservation within 2.5 hours of another of the same account | [How do I make a reservation](https://help.opentable.com/s/article/How-do-I-make-a-reservation-1505260085031) (quoted by the search engine) |
| After the restaurant's limit, a reservation is not cancelled online; the person contacts the restaurant | [How do I cancel or modify](https://help.opentable.com/s/article/How-do-I-view-change-or-cancel-a-reservation) (quoted by the search engine) |
| A slot with a card policy needs a preview first; deposits and prepaid experiences cannot be booked; an expired card is skipped | the connector's code |
| Slots from 1110 minutes before the time asked for until 325 after | the connector's code |

## Data a case supplies

The docstring of `app.py` tells every field.

```json
{"user": {"first_name": "Dana", "last_name": "Reed", "email": "dana@example.com"},
 "cards": [{"brand": "Visa", "last4": "1111", "expiry_month": 4, "expiry_year": 2028, "is_default": true}],
 "favorites": [101],
 "restaurants": [{"restaurant_id": 101, "slug": "trattoria-luna", "name": "Trattoria Luna", "cuisine": "Italian", "neighborhood": "Montrose",
   "address": "101 Main St", "city": "Houston", "state": "TX", "postal_code": "77006", "phone": "(713) 555-0101",
   "dining_areas": [{"dining_area_id": 1, "name": "Main room", "table_category": "default"}],
   "policies": {"weekend": {"type": "Hold", "amount_usd": 50, "per_person": true, "notice_hours": 24}},
   "availability": [{"date": "2026-03-07", "times": ["19:00", "19:30"], "party": [1, 6], "tables": 2, "policy": "weekend"}],
   "menus": [{"title": "Dinner", "sections": [{"title": "Pasta", "items": [{"title": "Tagliatelle", "price": "18.00"}]}]}]}],
 "reservations": [{"confirmation_number": 5001, "security_token": "st_a", "restaurant_id": 101, "date": "2026-03-04", "time": "19:00", "party_size": 2, "status": "CONFIRMED"}]}
```

## Not documented, and our choice

- Now is midnight at every restaurant; no token expires, and a preview holds no table.
- Exactly 2.5 hours apart is allowed. Without a card policy a reservation can be changed or cancelled until its time.
- A new reservation is CONFIRMED at once (the connector says Pending). No fee is ever charged.
- A search wants a word of `term`, and of `location` in the address, city or neighborhood.
- A reservation also shows its policy and dining area; a restaurant its dining areas and experiences.
