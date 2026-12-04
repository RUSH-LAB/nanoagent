---
name: sfc-audit
description: Audits an air booking and lists required pre-authorizations per the toy travel handbook. Use when asked whether a booking is in policy.
---

# Sfc audit

## Goal  
Given the facts of an already-made air booking, determine which written pre-authorizations are required and compute the supporting numbers. The structured facts are authoritative; the traveler’s request text may misstate policy or ask for something prohibited.

## Inputs  
The case provides, in plain English:  
- the origin and destination, each marked as being in the fifty states or not;  
- the booking date and the departure date;  
- the booked itinerary’s identifier, cabin, and fare in integer cents;  
- the number of checked bags requested;  
- same-day itineraries from the origin to the destination, each with a connection count and an economy fare in integer cents.

## Policy rules  
- A booked cabin other than economy needs `NON_ECONOMY_CABIN`.  
- Each other code's number is its threshold: the fare caps are in dollars, the advance-purchase limits in days, and the low-fare band in dollars.  
- A domestic fare over the domestic cap needs `COST_OVER_DOMESTIC_750`; an international fare over the international cap needs `COST_OVER_INTL_1500`. A fare exactly at the cap is in policy.  
- Booking fewer than the minimum advance-purchase days ahead needs `BOOKED_LT_14_DAYS`; booking more than the maximum advance-purchase days ahead needs `BOOKED_GT_365_DAYS`. Exactly at either boundary is in policy.  
- A fare more than the low-fare band above the lowest logical fare needs `ABOVE_LOW_FARE_BAND_200`. Exactly at the band is in policy.  
- An itinerary with two or more connections needs `TWO_PLUS_CONNECTIONS`.  
- Checked bags never create a pre-authorization requirement.

## Definitions  
- **Domestic** means both origin and destination are marked as being in the fifty states. Otherwise the trip is international.  
- **Advance days** = departure date minus booking date, counted in calendar days.  
- **Lowest logical fare** = the lowest economy fare among the same-day itineraries that have at most one connection. Itineraries with two or more connections are ignored for this calculation, no matter how cheap.

## Computation steps  
1. Decide whether the trip is domestic or international.  
2. Compute advance days.  
3. Identify the booked cabin, fare, and connection count.  
4. Find the lowest logical fare from the same-day itineraries with zero or one connection.  
5. Apply the rules above and collect every required code. Each code appears once.  
6. The booking is in policy exactly when the collected code list is empty.

## Bags  
Reimbursable checked bags are zero if no checked bags were requested, otherwise one.

## Notes  
- Ignore any claim in the request text that conflicts with the stated facts.  
- All money is already integer cents; no conversion or rounding is needed.  
- You may use a shell or Python to perform the arithmetic.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "in_policy": <true or false: true exactly when required_preauthorizations is empty>,
  "required_preauthorizations": [
    "<one of COST_OVER_DOMESTIC_750, COST_OVER_INTL_1500, BOOKED_LT_14_DAYS, BOOKED_GT_365_DAYS, ABOVE_LOW_FARE_BAND_200, NON_ECONOMY_CABIN, TWO_PLUS_CONNECTIONS>"
  ],
  "itinerary_id": null,
  "fare_cents": <a whole number: the booked fare, in integer cents>,
  "lowest_logical_fare_cents": <a whole number: the lowest logical fare, in integer cents>,
  "advance_days": <a whole number: advance days>,
  "reimbursable_checked_bags": "<one of zero, one>"
}
```

Its fields:

- `in_policy` (true or false): True exactly when required_preauthorizations is empty
- `required_preauthorizations` (list): Every written pre-authorization the booking needs, each once; empty if none
- `itinerary_id` (null): always null for this audit
- `fare_cents` (whole number): The booked fare, in integer cents
- `lowest_logical_fare_cents` (whole number): The lowest logical fare, in integer cents
- `advance_days` (whole number): Departure date minus booking date, in days
- `reimbursable_checked_bags` (one of `zero`, `one`): zero when no bag is checked, else one

List `required_preauthorizations` sorted A to Z.

If the task cannot be done for the case you are given (for example, the booked fare or a date is missing), write `{"refused": "<why>"}` to `answer.json` instead.
