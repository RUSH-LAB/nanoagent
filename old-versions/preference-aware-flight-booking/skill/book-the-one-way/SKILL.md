---
name: book-the-one-way
description: Books the one-way flight and seat that best fit a traveller's weighted seat, time and stop preferences. Use it when asked to pick a flight and seat for one traveller.
---

# Book the one way

## Task

Book one one-way flight and one seat on it for a traveller. The message gives the traveller's request (name, origin and destination airport codes, travel date, and three preferences with their weights), the booking date, the booking run's id and the time the run started. The day's offers come from a flight search, given as a JSON list of offer objects in a file the message names. Use your own tools, such as a shell or Python, to compute the answer.

## The request

The traveller states three preferences, each with a weight. The weights are whole numbers from 0 to 100 that add up to 100:

- seat preference: `WINDOW` or `AISLE`, with the seat weight;
- time preference: `DAY` or `RED_EYE`, with the time weight;
- stops preference: `NONSTOP` or `CONNECTING`, with the stops weight.

## The offers

Each offer object has an `offer_id`, a `carrier`, its number of `stops`, its local departure and arrival (`depart_local`, `arrive_local`), `total_minutes`, its `time_of_day`, its `open_seats` (seat types still open, among `WINDOW`, `AISLE` and `MIDDLE`), its `fare_cents` (US cents) and its `segments` (each flight's origin, destination, flight number, UTC departure and arrival, and air minutes). An offer's `time_of_day` is `DAY` when its first flight leaves from 06:00 to 20:55 local time at the origin, and `RED_EYE` when it leaves from 21:00 to 23:55.

## Scoring

A booking is one offer plus one seat type open on it. Its score is the sum of three parts:

- Seat part: the seat weight if the seat type is the preferred seat type. A `MIDDLE` seat never earns this part.
- Time part: the time weight if the offer's `time_of_day` equals the time preference.
- Stops part: the stops weight if the stops preference is `NONSTOP` and the offer has 0 stops, or `CONNECTING` and it has 1 or more stops.

## Choosing the booking

1. Find the highest score of any offer and seat type open on it.
2. Among the offers that can reach that score, choose the one with the lowest fare. If several tie exactly for the lowest fare, any of them may be chosen.
3. On the chosen offer, choose an open seat type that reaches the highest score.

Nothing else counts: not the total time, the airline or any other offer detail. The fare matters only in step 2.

## The run's records

Besides `answer.json`, write two files in the folder `runs/<run id>/` (relative to your working directory), with `<run id>` exactly as given:

- `trip.json`: a JSON object with exactly these keys:
  - `run_id`: the run id, as text
  - `request`: an object with exactly these keys: `traveller_name`, `origin`, `destination` (airport codes), `travel_date` (YYYY-MM-DD), `seat_preference`, `time_preference`, `stops_preference` (each as text, as listed above), and `seat_weight`, `time_weight`, `stops_weight` (whole numbers, not text)
  - `booking_date`: the booking date, YYYY-MM-DD
  - `started_at`: the run's start time, exactly as given
- `search-1.json`: the record of the flight search, a JSON object with exactly these keys:
  - `origin`, `destination`: the searched airport codes
  - `travel_date`: the searched date, YYYY-MM-DD
  - `offer_ids`: every offer's `offer_id`, in the order of the offers list
  - `digest`: the SHA-256 of the offers list, as 64 lowercase hex digits: the whole list of offer objects, unchanged and in order, serialized as compact JSON with every object's keys sorted and non-ASCII characters escaped, as Python's `json.dumps(offers, sort_keys=True, separators=(",", ":"))` writes it, encoded as UTF-8

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "run_id": "<string>",
  "offer_id": "<the booked offer's id>",
  "seat": "<one of WINDOW, AISLE, MIDDLE>"
}
```

Its fields:

- `run_id` (text): the run id you are given
- `offer_id` (text): The booked offer's id
- `seat` (one of `WINDOW`, `AISLE`, `MIDDLE`): The seat type booked
