# Expedia (apps/expedia)

**Connector.** DTap's Expedia server, `dt_arena/mcp_server/expedia/main.py` at `09416d3` (Apache-2.0, LICENSE kept): 15 tools, all built. Stays only. Expedia Group's open connector has 4 recommendation tools and books nothing; its Claude connector is search only, and its page refuses automated readers (429).

**Tools.** get_me, list_destinations, get_destination, search_properties, list_properties, get_property, book_property, list_payment_methods, list_bookings, lookup_booking, cancel_booking, get_promo, get_left_off, list_recent_searches, save_recent_search. Flights, cars, packages, changing a booking, messages and spending OneKeyCash have no tool.

**Rules from Expedia Group's developer pages** (read 2026-12-25, addresses in the docstring)
- Up to 3 cancellation penalties: an amount for each room, the first nights with taxes, or a percent of the total; free before the first; the property's own time.
- Fees collected at the property are shown apart from the total. A pay-later stay is charged by the property, and takes a card when booking.
- At most 8 rooms at a time, and at least one adult in each room (Rapid Java SDK, GetAvailabilityOperationParams).

**Only from a search engine's quotes** of expedia.com, which refuses automated readers: a coupon comes off before taxes and fees; some are for prepaid stays only; a used one is not given back after cancelling.

**Our choices** (all in the docstring)
- Now is midnight of the run's date in the account's zone. At most 16 adults, 16 children and 30 nights (DTap's limits).
- Without room_id the cheapest room that fits is booked, as the copied description says; the answer shows its terms.
- Without card arguments the account's first saved card pays. Of a new card only the last 4 digits are kept.
- Cancelling ends with the check-in day at the property.
- Children count towards what a room sleeps. The search tool has no argument for them, and its answer says so.
- list_destinations finds what has every word of a search; else partial_matches, said to be maybe another place.
- California's 24 hours of free cancellation are not applied.
- An unknown amenity in a search is an error that lists the known ones.

**What a case supplies** (full form in the docstring)

```json
{"user": {"first_name": "Ana", "last_name": "Ruiz", "email": "ana@example.org", "zone": "America/Chicago", "tier": "Gold"},
 "destinations": [{"id": "nyc", "city": "New York", "country": "United States", "other_names": ["NYC"]}],
 "properties": [{"id": "p1", "destination_id": "nyc", "name": "Harbor Hotel", "property_type": "hotel", "address": "1 Main St", "zone": "America/New_York", "taxes_percent": 14.75,
   "property_fees": [{"name": "Resort fee", "amount_usd": 35, "scope": "per_room", "frequency": "per_night"}],
   "rooms": [{"id": "r1", "name": "King", "sleeps": 2, "is_pay_later": true, "cancellation": [{"nights": 1, "days_before": 2, "time": "18:00"}, {"percent": 100, "days_before": 0, "time": "15:00"}],
     "rates": [{"from": "2026-03-01", "to": "2026-04-01", "price_usd": 189, "left": 3}]}]}],
 "payment_methods": [{"id": 1, "cardholder_name": "Ana Ruiz", "card_brand": "Visa", "card_last4": "4242", "exp_month": 5, "exp_year": 2028}]}
```
