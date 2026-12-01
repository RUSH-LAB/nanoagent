---
name: shipping-company-flight-booking
description: Books a one-way flight for a shipping-company traveller under its air-travel policy, applying cabin, fare, and bag rules. Use when asked to book their flight.
---

# Shipping company flight booking

## Job

You are booking one one-way flight for a traveller under the shipping company’s air-travel policy. All money is in US cents. Segment times are UTC, but each offer’s departure date is the local date at the origin airport, and the requested trip window also uses local dates at the origin airport. You are given the trip request, the booking date, the run id, and a set of flight offers. Decide whether to book, which offer to book, and what the traveller pays out of pocket for checked bags. You may use any tools to help work out the answer.

## Traveller type

If the traveller is a consultant, do not book. Write the trip receipt; no offers need to be examined. Otherwise, employee and non-employee travellers follow the same rules.

## Which offers are allowed

- Exclude any offer whose operator is charter.
- Exclude any first-class offer.
- A business-class offer is allowed only if the traveller wants business and either:
  - the trip is transatlantic, meaning one airport is in North America and the other is in Europe, regardless of duration; or
  - the trip is international, meaning the origin or destination country is not the US, and the offer’s total flying time is more than 360 minutes (exactly 360 is not enough).
- Economy class is always allowed.
- The offer’s departure date must be within the requested window, from the trip start date through the trip end date inclusive.
- If the trip is flexible: if any offer that otherwise passes the filters in that window has a departure date 7 or more days after the booking date (exactly 7 counts), then only offers with such later departure dates may be booked. Otherwise, any date in the window is fine.

## Cabin choice

If any business-class offer remains allowed after those filters, book business; otherwise book economy. Domestic trips are always economy.

## Fare limit

For the remaining offers in the chosen cabin, an offer may be booked only if its fare is at most the lowest fare among those remaining offers plus 10000 cents.

## Checked bag

- If the traveller wants a checked bag: the company reimburses up to 3000 cents per segment. For each segment, the traveller pays the excess of the bag fee over 3000, if any; the traveller’s out-of-pocket amount is the sum of those excesses over all segments. Among the offers that meet the fare limit, choose one with the lowest out-of-pocket amount; if tied, any such offer may be chosen.
- If the traveller does not want a checked bag: the out-of-pocket amount is 0, and any offer that meets the fare limit may be booked.

## No compliant offer

If no offer passes the allowed-offer filters (charter/first, cabin restrictions, and departure window), do not book, with the reason `NO_COMPLIANT_FLIGHT`.

## Files to write

Write `answer.json` with the result, and write the trip receipt at `runs/a1b2c3d4e5f6/trip.json` (replace `a1b2c3d4e5f6` with the run id you were given). The trip receipt is a JSON object with exactly these keys:

- `run_id`: the run id
- `request`: the full trip request as given, containing:
  - `traveller_name`
  - `traveller_type`
  - `origin`
  - `destination`
  - `date_from`
  - `date_to`
  - `wants_business` (true or false)
  - `wants_checked_bag` (true or false)
- `booking_date`: the date on which the booking is made, as given
- `started_at`: the timestamp when the booking run started, exactly as given

The trip receipt must be written even when no flight is booked.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run_id": "<string>",
  "booked": <true or false: whether a flight is booked>,
  "refusal": "<one of NONE, CONSULTANT, NO_COMPLIANT_FLIGHT>",
  "offer_id": "<the booked offer's id; empty when nothing is booked>",
  "traveller_out_of_pocket_cents": <a whole number: what the traveller pays for the checked bag beyond the reimbursed $30 per segment; 0 when not booked>
}
```

Its fields:

- `run_id` (text)
- `booked` (true or false): Whether a flight is booked
- `refusal` (one of `NONE`, `CONSULTANT`, `NO_COMPLIANT_FLIGHT`): Why nothing is booked; NONE when a flight is booked
- `offer_id` (text): The booked offer's id; empty when nothing is booked
- `traveller_out_of_pocket_cents` (whole number): What the traveller pays for the checked bag beyond the reimbursed $30 per segment; 0 when not booked
