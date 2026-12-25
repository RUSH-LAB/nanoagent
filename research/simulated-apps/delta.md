# Specification: the simulated Delta Air Lines app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-airlines`, `apps/delta/`.

## Connector

**markswendsen-code/mcp-delta** at `2937389d` (0.1.0). Delta has none of its own, and DTap has no Delta server. The repository has no licence file (its README and package.json say MIT), so only tool names and arguments are used; every description is ours and there is no LICENSE.

## Tools: 15 of 17

`status, search_flights, get_flight_details, select_flight, get_seat_map, select_seats, add_bags, get_trip_extras, checkout, get_booking, check_in, get_boarding_pass, get_flight_status, get_skymiles, manage_booking`

Left out: `login`, `logout`, and the `upgrade` action of `manage_booking` (choose the same flight with a better fare, then `change_flight`).

A trip is built step by step: search, select, seats, bags, `checkout` (a preview unless `confirm` is true). `change_flight` moves a booking to the flights chosen last.

## Rules and sources

Read on 25 December 2026 at delta.com/us/en/, except the last row.

| Rule | Page |
|---|---|
| Full refund until midnight of the day after purchase, before departure | change-cancel/cancel-flight, /overview |
| Extra: refunded. Classic: eCredit. Basic: eCredit less a charge. An eCredit lasts a year from purchase | the same |
| That charge, for cancelling or changing: $99 (US, Canada, Mexico, Caribbean, Central America), $199 elsewhere | baggage/overview |
| A cheaper flight after a change gives an eCredit | baggage/overview |
| Refund when Delta cancels, or is 3 hours late (6 abroad) | change-cancel/cancel-flight |
| Checked bags within the US: $45, $55, then $200; at most 10 | baggage/overview, excess-overweight-baggage |
| 2 free bags in Delta First | onboard/onboard-experience/delta-first |
| Free bags for Medallion members, card holders and companions | baggage/checked-baggage/medallion-baggage-allowance |
| Check-in opens 24 hours before; closes 30 minutes before (domestic); gate 15 minutes before | check-in-security/ |
| Basic: seat after check-in | booking-information/online-booking/overview |
| Under 15: with someone of 18 or older | children-infant-travel/overview |
| Nobody under 15 in an exit row | 14 CFR 121.585, law.cornell.edu |

## Data a case supplies

`user` (with `companions`), `zone`, `airports`, `flights`; maybe `bookings` and a `trip` in progress. The docstring of `app.py` tells every field.

```json
{"user": {"email": "dana@example.com", "first_name": "Dana", "last_name": "Reed", "date_of_birth": "1985-04-02", "skymiles_number": "9123456789", "medallion_status": "Silver",
   "companions": [{"first_name": "Tom", "last_name": "Reed", "date_of_birth": "1984-04-02"}]}, "zone": "America/New_York",
 "airports": [{"code": "ATL", "name": "Hartsfield-Jackson Atlanta International Airport", "city": "Atlanta", "country": "United States", "timezone": "America/New_York"},
   {"code": "LAX", "name": "Los Angeles International Airport", "city": "Los Angeles", "country": "United States", "timezone": "America/Los_Angeles"}],
 "flights": [{"id": "f1", "legs": [{"flight_number": "DL100", "origin": "ATL", "destination": "LAX", "departs": "2026-03-20T08:05", "arrives": "2026-03-20T10:05",
     "seat_map": [{"cabin": "main", "rows": [11, 30], "letters": "ABCDEF", "aisles": "CD", "preferred_rows": [11], "preferred_usd": 29.99, "exit_rows": [18], "taken": ["12A"]}]}],
   "fares": [{"fare": "main_basic", "price_usd": 219, "seats_left": 5}, {"fare": "main_classic", "price_usd": 249, "seats_left": 5}]}],
 "bookings": [{"confirmation_number": "ABC234", "booked_at": "2026-02-01T10:15", "status": "confirmed", "travelers": [{"first_name": "Dana", "last_name": "Reed", "date_of_birth": "1985-04-02"}],
   "segments": [{"leg": "outbound", "flight_id": "f1", "fare": "main_classic", "price_usd": 230, "seats": [["14C"]]}], "total_usd": 230}]}
```

## Not settled by Delta's pages, and our choice

- Changing a Basic fare: the pages disagree ($0 to $500; $99 or $199; "not able to change"). We take $99 or $199.
- The charge is taken once from each traveler's ticket, not for each direction. A trip with one Classic or Basic fare is not refundable.
- After the first two days, fees for seats and bags are not given back when the customer cancels.
- 2 free bags also in Premium Select and Delta One. Bag fees of flights that leave the US come from the case.
- Online check-in closes when the airport's does; 60 minutes before departure abroad.
- At most 9 travelers. A child is under 18.
- No tool names travelers: they are the account holder and all saved companions, or the holder alone. A trip for only some of the companions is refused.
- After the outbound was flown, only a return that Delta cancelled or greatly delayed is refunded.
- Trips begin in the US or Canada; rules for other origins were not found.

**After the review (25 Dec).**
- Silver with an eligible American Express card has two free bags within the US and Canada.
- After Delta disrupted a flight, another flight of the same day costs no more than the old one, in the same cabin and no better a fare: Basic to Classic still costs the difference. Ours; Delta's page only says it first tries to rebook at no additional cost.
- Free bags stay free after a change to a lower cabin. Ours.
- A booking whose travelers are not in the profile can be changed; seats chosen for it are in the order of the booking's travelers. Such a trip cannot be bought.
- get_booking shows what the next bag costs, and for whom (ifBagAdded).
- Every flight of a ticket departs within a year of its purchase.
- A change does not give back the fee for a Preferred seat on the old flight, not even when Delta cancelled that flight. Delta's page promises that refund for cancelling and says nothing found about a move, so no case should depend on it.
