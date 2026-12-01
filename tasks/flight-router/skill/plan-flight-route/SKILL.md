---
name: plan-flight-route
description: Finds a valid connecting flight route between two airports or cities, or explains why no route exists. Use when asked to find such a route.
---

# Plan flight route

## Job

Given a request that names an origin place and a destination place, find a directed route of connecting flights between them using the flight network in `data.json`. If no route is possible, choose the status that explains why.

## Data

`data.json` is a JSON object with two members:

- `AIRPORTS`: maps an IATA code to a two-item list `[city, country]`.
- `FLIGHTS`: maps an IATA code to a string of space-separated IATA codes; each code in the string is a direct flight from that airport.

Flights are directed: a flight from one airport to another does not mean the reverse exists. An empty `FLIGHTS` string means no outgoing flights. To find incoming flights to an airport, scan every `FLIGHTS` value for that airport's code.

## Resolve the places

From the request, identify the origin place and the destination place.

For each place, normalize by trimming whitespace and ignoring case, then build the set of airports it refers to:

- If the place is an IATA code in `AIRPORTS`, that code is the airport.
- If the place is exactly three letters but not in `AIRPORTS`, treat it as an unresolved airport code.
- If the place matches a city name in `AIRPORTS`, use every IATA code whose city matches that name. If a country is also supplied, use it to narrow the match.
- If no match is found, choose `no_such_airport` when the place appears to refer to an airport, such as a three-letter code or text containing "airport"; otherwise choose `no_such_city`.

Check the origin first. If the origin is unresolved, return that origin status and do not check the destination. Only when the origin is valid, resolve the destination in the same way.

## Choose the status

Use these checks in order.

1. If the origin is unresolved, return the origin's `no_such_airport` or `no_such_city`. If the origin is valid but the destination is unresolved, return the destination's `no_such_airport` or `no_such_city`.
2. If the origin airport set and the destination airport set share at least one IATA code, use `same_place`.
3. If every airport in the origin set has no outgoing flights, or every airport in the destination set has no incoming flights, use `no_flight`.
4. Search the flight graph for a route. If one is found, use `found`. If the search exhausts all reachable airports without reaching a destination airport, use `no_route`.

## Find a route

Treat each IATA code as a node and each code in a `FLIGHTS` string as a directed edge. Search from any origin airport to any destination airport. A valid route:

- starts at an origin airport and ends at a destination airport;
- contains at least two IATA codes;
- has no repeated IATA code;
- has, for every consecutive pair, the later code present in the earlier code's `FLIGHTS` string.

Any valid route is acceptable; it does not need to be the shortest. You may use a shell, Python, or any other available tool to read `data.json` and compute the route. If the status is `found`, the airport list is the chosen route from the origin to the destination.

## Resource files

This skill's folder holds these files beside this SKILL.md, the task's own data, the same for every case; read them from there:

- `data.json`

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of found, no_such_airport, no_such_city, same_place, no_flight, no_route>",
  "airports": [
    "<string>"
  ]
}
```

Its fields:

- `status` (one of `found`, `no_such_airport`, `no_such_city`, `same_place`, `no_flight`, `no_route`): found
- `airports` (list): IATA codes from origin to destination, without repeats and with a flight between each pair; empty unless found
