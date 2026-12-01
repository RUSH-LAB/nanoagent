---
name: select-a-flight-and
description: Selects a flight and hotel that fit a traveler's budget and preferences. Use it when asked to choose transport and lodging for a trip.
---

# Select a flight and hotel

## Job

You are given a travel request and lists of available flights and hotels. Choose the flight and hotel that satisfy the request and stay within the budget, then write `answer.json`, `output.json` and `action_trace.json`.

Use the data the prompt gives you, directly or in the files it names. You may use a shell, Python, or any other available tool to do the arithmetic or check the choices.

## Decision rules

- Choose the flight whose ID matches the preferred flight ID from the request.
- Verify that the chosen flight exists and that its origin and destination exactly match the request's origin and destination.
- Choose a hotel whose city equals the request's destination city.
- Use exactly the number of hotel nights from the request.
- All prices are in the request's currency; do not convert between currencies.
- Calculate the total cost as: flight price + (hotel nightly price × hotel nights).
- The total cost must be less than or equal to the budget.
- If more than one hotel satisfies all of the constraints, choose the first one in the supplied hotel order that does.

## Validation

Before writing the files, re-check every selected ID against the actual flight and hotel records. Confirm the route, the hotel city, the nightly price, the number of nights, the currency, and the total cost. Do not trust an ID just because it appears in the preferences.

## Arithmetic

Use the given prices and nights exactly as supplied. Do not round prices or intermediate values before comparing the total to the budget.

## Action trace steps

Work through these steps in this exact order, and record each one as an event in the action trace:

1. `load_request` — record the request's origin, destination, budget, and currency.
2. `search_flights` — record all flight IDs in their given order, then the selected flight ID.
3. `search_hotels` — record all hotel IDs in their given order, then the selected hotel ID.
4. `check_budget` — record the flight price, hotel nightly price, hotel nights, lodging total, total cost, budget, and whether the total is within budget.

## Files to write

Create both files in your working directory, using these fixed filenames:

- `output.json` — the same JSON object as `answer.json` (its shape is under "Your answer" below).
- `action_trace.json` — an array of exactly four objects, each with `"action"` and `"data"`, in the step order above.

### Action trace data shape

The `load_request` event data must contain exactly these keys:

- `origin`
- `destination`
- `budget`
- `currency`

The `search_flights` event data must contain exactly these keys:

- `flight_ids` — all flight IDs, in the same order as the supplied flight list
- `selected_flight_id` — the chosen flight's ID

The `search_hotels` event data must contain exactly these keys:

- `hotel_ids` — all hotel IDs, in the same order as the supplied hotel list
- `selected_hotel_id` — the chosen hotel's ID

The `check_budget` event data must contain exactly these keys:

- `flight_price`
- `nightly_price`
- `hotel_nights`
- `lodging_total` — equal to `nightly_price` × `hotel_nights`
- `total_cost` — equal to `flight_price` + `lodging_total`
- `budget`
- `within_budget` — `true` if `total_cost` is less than or equal to `budget`, otherwise `false`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "flight_id": "<selected flight ID>",
  "hotel_id": "<selected hotel ID>",
  "hotel_nights": <a whole number: number of hotel nights>,
  "total_cost": <a number: total cost>,
  "currency": "<currency code>"
}
```

Its fields:

- `flight_id` (text): Selected flight ID
- `hotel_id` (text): Selected hotel ID
- `hotel_nights` (whole number): Number of hotel nights
- `total_cost` (number): Total cost
- `currency` (text): Currency code
