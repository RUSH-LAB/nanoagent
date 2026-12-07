---
name: plan-flight-route
description: Find the route with the fewest flights between two airports or cities in OpenFlights' airports.dat and routes.dat, or say why there is none.
---

# Planning a route with OpenFlights data

Someone has OpenFlights' `airports.dat` and `routes.dat` (CSV files with no header row; see openflights.org/data for their columns) and wants to get from one place to another with the fewest flights. Go only by those two files.

## Airports and flights

- An airport is a row of `airports.dat` whose IATA code (the fifth column) is three capital letters. Rows with `\N` or anything else there are not airports. Its city (third column) and country (fourth) are as written; a city of `\N` is no city.
- A flight is a row of `routes.dat` (source airport code in the third column, destination code in the fifth, stops in the eighth) whose stops are `0`, whose source and destination differ, and whose two codes are both airports. A row with stops above 0 lands somewhere on the way that the file does not say, so it is not a flight. Which airline flies it does not matter.
- A flight goes one way only: a row from A to B is no flight from B to A.

## Places

- A place written as three capital letters is that airport's code.
- Anything else is a city name, which names every airport whose city matches it, in every country that has such a city. Matching ignores case and accents, and writes letters such as ø, æ and ł in plain Latin (Tromsø is Tromso).
- If no city has the whole name and it holds a comma, the part after the last comma is a country: "Portland, United States" names only the airports of cities called Portland in that country.

## Deciding

Take these in order; the first that holds is the result:

1. The origin names no airport: `no such airport` if it was a code, `no such city` if it was a city name. Then the same for the destination.
2. Origin and destination share an airport: `same place`.
3. None of the origin's airports has a flight out, or none of the destination's has a flight in: `no flights`.
4. No chain of flights, of any length, leads from one of the origin's airports to one of the destination's: `no route`.
5. Otherwise `found`: find the fewest flights it takes (a breadth-first search over the flights) and one route of that many flights, from any of the origin's airports to any of the destination's. When several routes tie, any of them will do.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own. When a route is found, the answer is three lines: `Result: found`, then `Flights: ` and the number of flights, then `Route: ` and the airport codes from origin to destination separated by spaces. Otherwise it is the single line `Result: ` and the result (`no such airport`, `no such city`, `same place`, `no flights` or `no route`). For example:

```
<answer>
Result: found
Flights: 2
Route: YYJ YVR NRT
</answer>
```
