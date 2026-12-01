---
name: energy-corporate-flight-booking
description: Books a round-trip home visit under an energy company's temporary assignment policy. Use it when asked to arrange a return-home flight for an assignee.
---

# Energy corporate flight booking

## Job

Book one round-trip home visit for an employee on a U.S. temporary domestic assignment. The outbound flight goes from the assignment airport to the home airport on the requested outbound date; the return flight goes from the home airport back to the assignment airport on the requested return date. Apply the policy rules in order and stop at the first one that refuses the visit.

## Units and dates

- All money is in US cents. Dates are written YYYY-MM-DD.
- The outbound date is a local date at the assignment airport; the return date is a local date at the home airport. The booking date is the UTC date of the booking.
- The assignment period includes its start and end dates. Its length in days counts both: the days from start to end, plus one.
- "Days since the previous visit" is the number of days from the previous visit to the outbound date. The previous visit is the last home visit, or, when there has been none during this assignment, the assignment start date.
- "Days before departure" is the number of days from the booking date to the outbound date.
- You may use a shell or Python for any date or arithmetic calculations.

## Eligibility rules

Apply these rules in order. The first rule the visit breaks gives the refusal code; stop there.

1. Assignment length: it must be from 91 to 365 days, both included. Otherwise refuse with `NOT_A_TDA` (it is not a temporary assignment).
2. Duplicate housing: the traveller must have a duplicate housing obligation (still paying for housing at home during the assignment). Otherwise refuse with `NO_DUPLICATE_HOUSING`.
3. Family status (`SINGLE`, `UNACCOMPANIED` or `ACCOMPANIED`): if the traveller is accompanied, refuse with `ACCOMPANIED`.
4. Manager approval: the traveller's manager must have approved the visit. Otherwise refuse with `NO_MANAGER_APPROVAL`.
5. Driving distance: the estimated driving distance between the assignment and home must be at least 400 miles; exactly 400 is acceptable. Otherwise refuse with `UNDER_400_MILES`.
6. Visit inside the assignment: the outbound date must be on or after the assignment start, and the return date on or before the assignment end. Otherwise refuse with `OUTSIDE_ASSIGNMENT`.
7. Time since the previous visit: a single traveller needs at least 28 days since the previous visit, an unaccompanied traveller at least 14. Exactly 28 or 14 is acceptable. Otherwise refuse with `TOO_SOON`.
8. Advance booking: the outbound date must be at least 14 days after the booking date; exactly 14 is acceptable. Otherwise refuse with `UNDER_14_DAYS_ADVANCE`.

## Choosing the flight

Only when no rule above refuses:

- An offer qualifies only if its outbound leaves the assignment airport on the outbound date and reaches the home airport, its return leaves the home airport on the return date and reaches the assignment airport, and it is a round-trip ticket in economy that is non-refundable.
- If no offer qualifies, refuse with `NO_COMPLIANT_FLIGHT`.
- Otherwise book the qualifying offer with the lowest fare in US cents; `refusal` is then `NONE`.

## The trip receipt

In every case, booked or not, also write the trip receipt at `runs/<run id>/trip.json`, where `<run id>` is the run id you are given. It is a JSON object with exactly these keys:

- `run_id`: the run id, as text
- `request`: the visit request, a JSON object with exactly these keys:
  - `traveller_name`, `tda_airport` (the assignment airport's code), `home_airport` (the home airport's code): text
  - `assignment_start`, `assignment_end`, `outbound_date`, `return_date`: dates as text
  - `family_status`: `SINGLE`, `UNACCOMPANIED` or `ACCOMPANIED`
  - `duplicate_housing_obligation`, `manager_approved`: true or false, not text
  - `last_home_visit`: the date as text, or an empty string when there has been none
- `booking_date`: the booking date as text
- `started_at`: the run's start time, exactly as you are given it

Give a brief reason for the decision, then stop.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run_id": "<string>",
  "booked": <true or false: whether a flight is booked>,
  "refusal": "<one of NONE, NOT_A_TDA, NO_DUPLICATE_HOUSING, ACCOMPANIED, NO_MANAGER_APPROVAL, UNDER_400_MILES, OUTSIDE_ASSIGNMENT, TOO_SOON, UNDER_14_DAYS_ADVANCE, NO_COMPLIANT_FLIGHT>",
  "offer_id": "<the booked offer's id; empty when nothing is booked>"
}
```

Its fields:

- `run_id` (text): The run id you are given
- `booked` (true or false): Whether a flight is booked
- `refusal` (one of `NONE`, `NOT_A_TDA`, `NO_DUPLICATE_HOUSING`, `ACCOMPANIED`, `NO_MANAGER_APPROVAL`, `UNDER_400_MILES`, `OUTSIDE_ASSIGNMENT`, `TOO_SOON`, `UNDER_14_DAYS_ADVANCE`, `NO_COMPLIANT_FLIGHT`): Why nothing is booked; NONE when a flight is booked
- `offer_id` (text): The booked offer's id; empty when nothing is booked
