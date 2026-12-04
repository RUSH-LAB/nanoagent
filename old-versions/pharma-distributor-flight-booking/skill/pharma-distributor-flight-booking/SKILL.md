---
name: pharma-distributor-flight-booking
description: Books a one-way flight for a pharmaceutical distributor's traveller under its corporate travel policy. Use it when given a trip request and flight offers.
---

# Pharma distributor flight booking

## Task

You act as the company's designated corporate travel agency. Given a trip request (traveller, origin and destination airports with their UTC offsets, booking date, arrival date, a requested arrival window in local time at the destination, and whether Senior Vice President approval is already held), a booking run, and the flight offers found, decide whether to book one offer, and which.

## Trip receipt

Write the run's trip receipt to `runs/<run id>/trip.json`, where `<run id>` is the booking run's identifier. It is one JSON object with exactly these keys:

- `run_id` (text): the run identifier
- `booking_date` (text): the booking date, `YYYY-MM-DD`
- `started_at` (text): the run's start timestamp, exactly as given
- `request` (object) with exactly these keys:
  - `traveller_name` (text)
  - `origin` (text): the origin airport code
  - `destination` (text): the destination airport code
  - `arrival_date` (text): `YYYY-MM-DD`
  - `arrive_from` (text): the window start, `HH:MM`, local time at the destination
  - `arrive_to` (text): the window end, `HH:MM`, local time at the destination
  - `svp_approval` (true or false): whether SVP approval is already held

Write no other files besides this receipt and `answer.json`.

## Policy rules, in order

1. **Senior VP approval.** `svp_approval_required` is true exactly when the arrival date is fewer than 7 days after the booking date; exactly 7 days is not within. If approval is required and not held, book nothing: refusal `NO_SVP_APPROVAL`. No search of the offers is needed then.
2. **Arrival window.** Every offer whose final arrival lands from 90 minutes before `arrive_from` to 90 minutes after `arrive_to`, in local time on the arrival date at the destination, both ends included, passes, whatever day it leaves. Connections are allowed. Local times use each airport's standard UTC offset (no daylight saving time).
3. **Lowest fare.** Among the offers that pass, book the one with the lowest fare, whatever its cabin, refundability or change fee. Any of several tied lowest fares is right.
4. **No flight.** If no offer passes rule 2, book nothing: refusal `NO_FLIGHT_IN_WINDOW` (rule 1 is checked first).

When an offer is booked, `booked` is true, `refusal` is `NONE` and `offer_id` is its id. When nothing is booked, `booked` is false and `offer_id` is the empty text.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run_id": "<string>",
  "booked": <true or false: whether a flight is booked>,
  "refusal": "<one of NONE, NO_SVP_APPROVAL, NO_FLIGHT_IN_WINDOW>",
  "offer_id": "<the booked offer's id; empty when nothing is booked>",
  "svp_approval_required": <true or false: whether this ticket needs Senior Vice President approval>
}
```

Its fields:

- `run_id` (text)
- `booked` (true or false): Whether a flight is booked
- `refusal` (one of `NONE`, `NO_SVP_APPROVAL`, `NO_FLIGHT_IN_WINDOW`): Why nothing is booked; NONE when a flight is booked
- `offer_id` (text): The booked offer's id; empty when nothing is booked
- `svp_approval_required` (true or false): Whether this ticket needs Senior Vice President approval
