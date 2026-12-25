# Specification: the simulated United Airlines app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-airlines`, `apps/united/`.

## Connector

**DTap's United server**, `dt_arena/mcp_server/united/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). United has none of its own that we found. markswendsen-code/mcp-united `a36187b6` has no licence file. `connector.json` comes from DTap's signatures and docstrings through its locked FastMCP 2.14.7; "(Local Sandbox)" and one word "sandbox" are cut.

## Tools: 12 of 16

`get_me, list_airports, get_airport, search_flights, get_flight, get_flight_status, book_flight, list_bookings, lookup_booking, cancel_booking, list_travel_credits, get_promo`

Left out: `login`, `register`, and the two tools for recent searches, which serve no errand. DTap has no tool to change a booking, choose seats, add bags or check in. A trip is changed by cancelling it and booking with the credit.

## Rules and sources

united.com refuses automated readers. These pages were read as a search engine shows them, so they are the weakest sources of the three airlines.

| Rule | Source |
|---|---|
| Full refund: whole reservation cancelled within 24 hours, made a week or more before departure; Basic Economy too | united.com flexible-booking-options; contract of carriage, Rule 27 |
| Basic Economy after 24 hours: partial travel credit, no changes | united.com basic-economy |
| Other non-refundable fares: a future flight credit | united.com flight-change, travel-credit |
| Flight credit: the trip must begin before its date. Certificate: book before its date, rest stays. Not combined | united.com travel-credit |
| A flight United cancels is refunded; so is one arriving 3 hours late, or 6 abroad | contract, Rule 27; 14 CFR 260.2, read at law.cornell.edu |
| Not cancelled before departure: lost | contract, Rules 5 and 27 |

## Data a case supplies

Times are local to each airport. The docstring of `app.py` tells every field.

```json
{"user": {"email": "dana@example.com", "first_name": "Dana", "last_name": "Reed", "mileageplus_number": "MP123456789"}, "zone": "America/Chicago",
 "airports": [{"code": "ORD", "name": "O'Hare International Airport", "city": "Chicago", "state": "IL", "country": "United States", "timezone": "America/Chicago"}],
 "flights": [{"id": "f1",
   "legs": [{"flight_number": "UA1234", "origin": "ORD", "destination": "SFO", "departs": "2026-03-20T08:05", "arrives": "2026-03-20T10:45", "gate": "B12", "status": "On time"}],
   "fares": [{"fare_class": "basic_economy", "price_usd": 219, "seats_left": 5, "cancel_fee_usd": 49.5}, {"fare_class": "economy", "price_usd": 249, "seats_left": 5}]}],
 "bookings": [{"id": "b1", "confirmation_code": "ABC234", "booked_at": "2026-03-01T10:15", "contact_email": "dana@example.com", "status": "confirmed",
   "segments": [{"leg": "outbound", "flight_id": "f1", "fare_class": "economy", "price_usd": 230}],
   "passengers": [{"first_name": "Dana", "last_name": "Reed", "date_of_birth": "1985-04-02"}], "total_price_usd": 230}],
 "travel_credits": [{"id": "5", "kind": "future_flight_credit", "amount_usd": 80.5, "issued_on": "2025-06-01", "expires_on": "2026-05-20", "traveler": {"first_name": "Dana", "last_name": "Reed"}}],
 "promo_codes": [{"code": "EXPLORER25", "discount_type": "percent", "discount_value": 25, "active": true, "fare_classes": ["basic_economy", "economy"]}]}
```

## Not documented, and our choice

- The Basic Economy cancellation fee is the case's: no page of United's gives it. Other sites say $49.50 for each domestic direction.
- Mixed fares: refundable only when all are.
- A cancelled ticket becomes one credit for each traveler, for what it cost less the fee, however it was paid, for a year from the purchase. A refund restores the credit that paid.
- A flight credit pays only its traveler's ticket and keeps what is left. One credit a booking, as the tool takes one.
- A return must be the outbound's reverse.
- Only children under 15: refused, as United's service for them cannot be booked here (ages from other sites).
- 9 travelers at most (DTap). Card only; miles are shown, not spent.
- An airport must be given by its code; `list_airports` finds it by city, name or `other_names`.
- A return the airline cancelled or greatly delayed after the outbound was flown is refunded by its share of the price (manager's decision; no page settles the sum).
- A child under 15 needs someone of 18 or older on the booking.
- list_airports finds the airports that have every word of a search; else `airports` is empty and `partial_matches` holds those that lack the fewest (SFO for San Jose). Write state as the two letters and give other_names for what people say (NYC, New York City for EWR).
