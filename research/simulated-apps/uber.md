# apps/uber: Uber rides (spec)

**Connector.** github.com/benjamin-di/uber-mcp-server 0.12.1, commit 62cb343, MIT (licence kept beside the app). Uber's own server
lists its tools only after sign-in, so it could not be copied. The other open one with bookings, 199-mcp/mcp-uber, has no licence.

**Tools, 11 of 13.** uber_places, uber_ride_options, uber_request_ride, uber_reserve_ride, uber_reservation, uber_cancel_reservation,
uber_ride_status, uber_cancel_ride, uber_trips, uber_trip, uber_account. Left out: uber_connect (sign-in), uber_status (server upkeep).

**Rules and where they come from**

| Rule | Source |
|---|---|
| Two calls: preview with confirm_token, then confirm; a used token answers the same again | connector code |
| Reserving confirms with the token alone; requesting repeats the same arguments | connector code |
| One ride at a time; no two reservations within an hour; caps per ride and per 24 hours | connector code |
| Several terminals: one must be named. At most 4 stops, not with Reserve | connector code |
| Reserve 30 minutes to 90 days ahead | help.uber.com, what-is-uber-reserve |
| Cancelling free up to 60 minutes before pickup; later a fee once a driver has accepted | help.uber.com, using-uber-reserve |
| Airport pickups can be reserved | help.uber.com, using-uber-reserve (the connector leaves these to Uber's app) |

**Our choices, where nothing settles it.** The clock stands at midnight of the run's date in `zone`, so a ride just requested keeps
looking for a driver. Cancelling without a driver is free; with one, the data gives the fee; a ride under way cannot be cancelled.
Prices come only from the data: a trip with no route is refused by name. A route holds both ways unless `one_way`. A text needs every
word to fit, and a city, state or postcode alone is no place. A cancelled booking still counts towards the 24 hours' cap.

**What a case supplies** (US dollars, miles; full form in the docstring)

```json
{"user": {"first_name": "Michael"}, "zone": "America/New_York",
 "here": {"city": "Scranton", "latitude": 41.41, "longitude": -75.66},
 "caps": {"per_ride": 150, "per_24h": 300},
 "payment_methods": [{"id": "00000000-0000-4000-8000-000000000001", "name": "Visa ••••4242", "type": "braintree"}],
 "options": [{"name": "UberX", "tier": "Economy", "seats": 4, "reserve_cancel_fee": 10}],
 "places": [{"id": "ChIJhome0001", "name": "126 Kellum Court", "address": "Scranton, PA 18510", "latitude": 41.418, "longitude": -75.633},
            {"id": "ChIJavp00001", "name": "Wilkes-Barre/Scranton International Airport (AVP)", "address": "100 Terminal Dr, Avoca, PA 18641", "kind": "airport", "latitude": 41.3385, "longitude": -75.7234}],
 "saved": [{"label": "Home", "place": "ChIJhome0001"}],
 "routes": [{"from": "ChIJhome0001", "to": "ChIJavp00001", "miles": 10.8, "minutes": 19,
             "options": [{"option": "UberX", "price": 27.94, "pickup_minutes": 6, "reserve_price": 34.5}]}]}
```

A verifier reads `current_ride`, `reservations`, `trips` and `caps.spent_24h`.
