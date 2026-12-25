# Specification: the simulated Southwest Airlines app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-airlines`, `apps/southwest/`.

## Connector

**DTap's Southwest server**, `dt_arena/mcp_server/southwest/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). Southwest has none of its own that we found. markswendsen-code/mcp-southwest `9cbed373` has no licence file. `connector.json` is made as for United.

## Tools: 12 of 16

`get_me, list_airports, get_airport, search_flights, get_flight, get_flight_status, get_low_fare_calendar, book_flight, list_bookings, lookup_booking, cancel_booking, get_promo`

Left out: `login`, `register`, and the two tools for recent searches, which serve no errand. DTap has no tool to change a booking, check in, add bags, or list and spend flight credits.

## Rules and sources

Read on 25 December 2026. COC = contract of carriage, 59th revision, 6 November 2026, southwest.com/contractofcarriage.

| Rule | Source |
|---|---|
| Basic and Choice are not refundable; Choice Preferred and Choice Extra are; no cancel fee | southwest.com/fare-information; COC 3.e, 4.c |
| Any fare can be refunded within 24 hours of booking; so can a flight Southwest cancels or delays 3 hours (6 abroad) | help center, refund-policy |
| Basic: flight credit, travel completed within 6 months of booking; cancelled 6 months or more after ticketing: forfeited | help center, flight-credits; COC 4.c(4)(ii) |
| Choice: Transferable Flight Credit, 12 months | the same; COC 4.c(4)(iii) |
| Basic with another fare on one ticket: transferable credit; a refundable fare is still refunded | COC 4.c(3)(viii), 4.c(4)(iii) |
| Cancel 10 minutes before the scheduled departure | COC 2.a(2) |
| Under 5: with someone of 12 or more. 5 to 11 alone: a paid service | COC 6.c(2) |

## Data a case supplies

As United's, with flight numbers `WN1234`, `rapid_rewards_number`, no credits and no fees. The docstring of `app.py` tells every field.

```json
{"user": {"email": "dana@example.com", "first_name": "Dana", "last_name": "Reed", "rapid_rewards_number": "123456789"}, "zone": "America/Chicago",
 "airports": [{"code": "DAL", "name": "Dallas Love Field", "city": "Dallas", "state": "TX", "country": "United States", "timezone": "America/Chicago"}],
 "flights": [{"id": "f1", "legs": [{"flight_number": "WN1234", "origin": "DAL", "destination": "DEN", "departs": "2026-03-20T08:05", "arrives": "2026-03-20T09:10"}],
   "fares": [{"fare_class": "basic", "price_usd": 119, "seats_left": 5}, {"fare_class": "choice", "price_usd": 149, "seats_left": 5}]}],
 "bookings": [{"id": "b1", "confirmation_code": "ABC234", "booked_at": "2026-03-01T10:15", "contact_email": "dana@example.com", "status": "confirmed",
   "segments": [{"leg": "outbound", "flight_id": "f1", "fare_class": "choice", "price_usd": 130}],
   "passengers": [{"first_name": "Dana", "last_name": "Reed", "date_of_birth": "1985-04-02"}], "total_price_usd": 130}]}
```

## Not documented, and our choice

- Southwest lets the customer choose a refund or a credit; the tool has no such choice, so what can be refunded is.
- 8 travelers at most (DTap); Southwest only says 10 or more is a group. Card only; points and credits cannot be spent.
- Children under 12 alone: refused, since no tool books the service.
- The calendar's round trip is the cheapest pair of flights `nights` apart, as DTap has it; Southwest's own shows one way.
- A transferable credit from a ticket with a Basic fare lasts 12 months.
- A delay that breaks a connection counts as a cancelled flight. A flight so late that it is refunded can be cancelled until it leaves.
- A return must be the outbound's reverse.
- After the outbound was flown, an unused return can be cancelled when no fare is Basic, or when Southwest cancelled or greatly delayed it: what was paid for it is given back (COC 4.c on unused segments; manager's decision).
- The 24-hour refund: the help page sets no condition, the Customer Service Plan (16 October 2026, point 4) wants a booking made a week or more before departure. The app follows the help page; no case should depend on it.
- A promo code's discount is shared out only over the fares it came off.
- list_airports finds the airports that have every word of a search; else `airports` is empty and `partial_matches` holds those that lack the fewest (SFO for San Jose). Write state as the two letters and give other_names for what people say (NYC, New York City for EWR).
