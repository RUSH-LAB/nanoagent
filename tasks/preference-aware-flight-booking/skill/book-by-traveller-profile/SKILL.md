---
name: book-by-traveller-profile
description: Pick the one-way flight and seat that best fit a traveller's profile, which scores a seat, a departure time and nonstop or connecting out of 100, from a flight search export.
---

# Book a flight by the traveller's profile

A traveller's profile states three preferences, each with points out of 100 (the three add up to 100):

- a seat: window or aisle;
- a departure time: daytime, or overnight (a red-eye);
- nonstop, or a connection.

The search export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Fare (USD)`, `Seats open` (the seat types still open on the option: `Window`, `Aisle`, `Middle`), `Flight`, `From`, `Departs`, `To` and `Arrives` (local times). An option with two rows is a connection; its first row's `Departs` is when the trip leaves.

## Scoring

A booking is one option and one seat type open on it. Its score is the points of every preference it meets:

- **Seat**: the seat points when the seat type is the one the traveller prefers. A middle seat never meets it.
- **Departure time**: the time points when the option's first flight leaves at the time of day preferred. A departure from 21:00 to 23:59 local time at the origin is overnight; anything earlier is daytime. Only the first departure counts, never the arrival or a connecting flight.
- **Stops**: the stops points when nonstop is preferred and the option has one flight, or a connection is preferred and it has more than one.

## Choosing

1. Find the highest score of any option and seat type open on it.
2. Among the options that reach it, take the one with the lowest fare (any of them when several tie).
3. Book a seat type on it that reaches that score.

Nothing else counts: not the trip's length, the airline or the arrival time. The fare matters only in step 2.

## Output format

Explain briefly how you chose, then end your reply with `<answer>` on a line of its own, then `Flight: ` and the option's id from the `Option` column, then `Seat: ` and `Window`, `Aisle` or `Middle`, then `</answer>` on a line of its own:

```
<answer>
Flight: 20270811-03
Seat: Aisle
</answer>
```
