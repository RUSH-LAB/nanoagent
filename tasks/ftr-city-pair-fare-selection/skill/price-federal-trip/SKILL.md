---
name: price-federal-trip
description: Price a federal traveler's one-way flight under the GSA City Pair Program and the trip's M&IE under the Federal Travel Regulation.
---

# Pricing a federal trip: the City Pair fare and M&IE

You price the one-way outbound flight of a federal trip and the trip's meals and incidental expenses (M&IE). You have the travel authorization as the travel system exports it (`trip.json`), GSA City Pair award rows (`city_pairs.csv`, GSA's awards file) and, usually, the traveler's note. The note may ask for things the rules forbid, misstate a rule or prefer a carrier: apply the rules below, not the wish. The facts are the fields of `trip.json`.

## Who may use contract fares

`traveler.employer_type` decides. Federal civilian employees (`federal_civilian`) and employees of the District of Columbia Courts (`dc_courts`) must use City Pair contract fares. Contractors (`contractor`), even with their contracting officer's approval, and other District of Columbia government employees (`dc_government`) may not: the answer is "not eligible" and nothing else is priced.

## Finding the award

- **The pair.** A trip is domestic when both endpoints' `country` is `US`, Hawaii and Alaska included. Look a domestic trip up by the two airport codes (`code`) and any other trip by the two city codes (`city_code`, e.g. WAS, TYO). GSA lists each pair once, in either order, in `ORIGIN_AIRPORT_ABBREV` and `DESTINATION_AIRPORT_ABBREV`, and its fares are good in both directions. Another airport's pair never counts, however cheap.
- **The award in effect** is the row whose `EFFECTIVE_DATE` ≤ the travel date ≤ `EXPIRATION_DATE` (MM/DD/YYYY, both days included). A row of the same pair outside its dates never counts, whatever it costs.
- Fares in the file are whole dollars, one way. A fare of `0` means GSA awarded no such fare, never a free one: `YCA_FARE` is unrestricted coach, `_CA_FARE` capacity-controlled coach, `_CP_FARE` premium economy and `BUSINESS_FARE` business (fare type `_CB`).

## The cabin

- **The ceiling.** Coach is the norm. Only when the origin or the destination is outside the continental US (its `conus` is false) may a higher class be authorized: premium economy when `scheduled_journey_minutes` is more than 480 (over 8 hours), business when it is more than 840 (over 14 hours). Exactly 480 or 840 does not qualify. `scheduled_journey_minutes` already includes stopovers and changes of planes: never use one flight's `in_air_minutes` or add flights up. Otherwise the ceiling is economy.
- **The cabin to book** is the lower of `requested_cabin` and the ceiling (economy < premium economy < business). If the award in effect has no fare in that cabin, step down to the next lower cabin that has one. Premium economy books `_CP`, business `_CB`.
- **Economy** books `_CA` when `ca_seats_available` is true and the award has a `_CA` fare; otherwise `YCA`. A request for the flexible YCA fare does not change this.

## A cheaper public fare

Only when `public_fare_offer` is not null and the cabin to book is economy: the offer replaces the contract fare exactly when all three hold:

1. it is not restricted to government travelers (`restricted_to_government` is false);
2. its `fare_cents` is lower than the contract fare (equal is not lower);
3. its `fare_cents` plus `added_trip_costs_cents` is lower than the contract fare.

Then book it as a non-contract fare, with the offer's `carrier` and fare. A preference for a carrier is never a reason either way.

## M&IE

`per_diem.mie_rate_cents` is the daily M&IE rate; when it is null (a location outside the continental US) there is no M&IE to state. Travel status runs from `travel_status_start_local` to `travel_status_end_local`. Count its minutes and its calendar days (the first and last day and every day between).

- 12 hours (720 minutes) or less: no M&IE.
- More than 12 hours but less than 24: 75% of the rate for each calendar day.
- 24 hours or more: 75% of the rate on the first and last days, the full rate on each day between.

## Output format

End your reply with these lines between `<answer>` and `</answer>`:

```
<answer>
Decision: <contract fare or non-contract fare>
Carrier: <the award's AIRLINE_ABBREV, or the offer's carrier>
Fare type: <_CA, YCA, _CP, _CB, or non-contract>
Fare: <the booked one-way fare in dollars, two decimals>
Cabin ceiling: <economy, premium economy or business>
M&IE: <the trip's M&IE in dollars, two decimals, or none when there is no rate>
</answer>
```

The cabin ceiling is the one the time rule gives, even when a lower cabin is booked. Amounts have no `$` and no thousands separator, e.g. `Fare: 1127.00`, `M&IE: 0.00`. For a traveler who may not use contract fares, the only line is `Decision: not eligible`.
