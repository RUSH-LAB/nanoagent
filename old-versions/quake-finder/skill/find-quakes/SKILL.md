---
name: find-quakes
description: Finds earthquakes near a city within a radius and minimum magnitude for that city's local calendar year, then gives the biggest and nearest. Use when asked to list quakes around a city in a year.
---

# Find quakes

## Job

Given a city, a year, a radius in kilometres, and a minimum magnitude, find every earthquake in the USGS catalogue that happened during that city's own local calendar year, was at least that strong, and was within that distance of the city. Then identify the largest and closest of those events, and provide the full list of qualifying event IDs.

## Inputs

The case data arrives as plain English sentences. It will name:

- the city,
- the calendar year,
- the radius in kilometres,
- the minimum magnitude, with one decimal.

Use those values exactly.

## Local-time window

The catalogue timestamps are UTC. The city's year runs from Jan 1 00:00 in the city's local time to the next Jan 1 00:00 local time. Convert both boundaries to UTC:

- Determine the city's UTC offset in effect on Jan 1 of that year.
- Subtract that offset from each local boundary. For a positive offset, the UTC boundary is earlier; for a negative offset, it is later.
- The lower bound is inclusive; the upper bound is exclusive.

## Fetch the catalogue

Fetch events from the USGS Earthquake Catalog FDSN event API. Use:

- the city's latitude and longitude,
- a search radius slightly larger than the given radius,
- a minimum magnitude slightly lower than the given minimum,
- a time window starting at least one day before the local-year start in UTC and ending at least one day after the local-year end in UTC.

Use a large result limit and collect all events in that widened window. The response is GeoJSON; each feature has an event ID, a time in integer milliseconds since 1970-01-01 UTC, a magnitude, and latitude/longitude.

## Compute distances and filter

For every returned feature with a numeric magnitude, compute the great-circle distance from the city to the event's coordinates using the haversine formula on a sphere of radius 6371.0 km. Round the distance to three decimal places.

A feature qualifies only when all three conditions hold:

- its time is at or after the local-year start UTC and strictly before the local-year end UTC;
- its magnitude, compared as a decimal, is greater than or equal to the given minimum magnitude;
- its rounded distance is less than or equal to the given radius.

Do not include events outside those bounds, even if the widened search returned them.

## Ordering and ties

Sort the qualifying events by time ascending; if two events have the same time, sort by event ID ascending. Use that same order in the log file.

For the largest event, choose the one with the highest magnitude; if tied, choose the one with the earliest time; if still tied, choose the one with the earliest ID.

For the closest event, choose the one with the smallest distance; if tied, choose the one with the earliest time; if still tied, choose the one with the earliest ID.

If no events qualify, there are no IDs to report and the count is zero.

## Log file

Write a JSON-lines log file at `quakes/receipts.jsonl` in the working directory. Create the `quakes` directory if needed. It must contain one line for each catalogue request you make; in this task there is one request, so one line.

Each line is a JSON object with exactly these keys:

- `"call"` – an integer numbering the request, starting at 1.
- `"events"` – the qualifying events, each as `[id, time_ms, magnitude, latitude, longitude]`, in the same order as the final event list. Use the magnitude exactly as the catalogue's JSON text writes it, as a string (a JSON number 6.4 becomes "6.4", a whole 8 becomes "8"); do not round or reformat it. Write the id as text, the time as a whole number, and the latitude and longitude as the numbers the GeoJSON gives. If none qualify, this is an empty list.
- `"prev"` – the previous line's `sha256` value; for the first line use `""`.
- `"query"` – a list containing, in order: the city's latitude, the city's longitude, the given radius as a whole number, the local-year start in UTC as an ISO timestamp ending in `Z`, the local-year end in UTC as an ISO timestamp ending in `Z`, and the given minimum magnitude as a string.
- `"sha256"` – the lowercase SHA-256 hex digest of the UTF-8 bytes of the same object without the `sha256` key, serialized as JSON with its keys sorted and the default separators `", "` and `": "` (Python's `json.dumps(body, sort_keys=True)`). The line written is the object with `sha256` included, serialized the same way, followed by a newline.

Append an additional line if more than one request is needed.

## Tools

You may use any available tooling, such as a shell, `curl`, or Python, to make the HTTP request and perform calculations. The final result must be based on the fetched catalogue data and the rules above.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "event_ids": [
    "<string>"
  ],
  "count": <a whole number: how many qualifying events>,
  "largest_id": "<the id of the largest event (ties>",
  "closest_id": "<the id of the event closest to the city (ties>"
}
```

Its fields:

- `event_ids` (list): Every qualifying event's id, oldest first
- `count` (whole number): How many qualifying events
- `largest_id` (text): The id of the largest event (ties
- `closest_id` (text): The id of the event closest to the city (ties

List `event_ids` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
