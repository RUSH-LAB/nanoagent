---
name: find-live-stations
description: Finds nearby Citi Bike stations from a captured feed snapshot. Use it when asked for current bike availability near NYC coordinates.
---

# Find live stations

## Goal

Given a query point and a captured snapshot of Citi Bike's official feeds, find every station within 100 yards that is installed, renting, and has at least one bike available.

## Input

The message provides the query point as latitude and longitude in WGS84 decimal degrees, plus the captured feed data. Use only the supplied data; do not fetch a live feed, ask the user to obtain one, or modify the supplied data.

If the message does not include usable coordinates, ask for the coordinates or for confirmation of an approximate location. Do not geocode place names, and never claim a guessed location is verified.

## Qualifying stations

The captured data has two parts: station details and status details. For each station, the details give an identifier, a name, latitude, and longitude; the status gives the same identifier, whether the station is installed, whether it is renting, and the number of bikes available. Join the two parts by station identifier.

Only stations present in both parts can qualify. A station qualifies only when all of these are true:
- it is installed;
- it is renting;
- it has at least one bike available;
- its great-circle distance from the query point is at most 91.44 meters (100 yards).

If the data uses 1/0 for installed or renting, treat 1 as true and 0 as false.

## Distance

Use the Haversine formula with an Earth radius of 6371008.8 meters. Do not round the distance before comparing it to 91.44 meters. Use the coordinates as given in WGS84 decimal degrees; do not round them.

## Reporting

Report every qualifying station; do not invent or omit any. For each station, use its identifier, name, latitude, longitude, and number of bikes available exactly as they appear in the supplied data. Sort the stations by station identifier in lexicographic order, comparing identifiers as text. Station identifiers are unique, so no tie-break is needed. If no station qualifies, the list is empty.

Availability is as of the captured snapshot, not a guarantee of availability on arrival.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "stations": [
    {
      "station_id": "<string>",
      "name": "<string>",
      "latitude": <a number: number>,
      "longitude": <a number: number>,
      "num_bikes_available": <a whole number: integer>
    }
  ]
}
```

Its fields:

- `stations` (list): All qualifying stations, sorted lexicographically by station_id
  - `station_id` (text)
  - `name` (text)
  - `latitude` (number)
  - `longitude` (number)
  - `num_bikes_available` (whole number)
