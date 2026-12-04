---
name: shortest-tour
description: Finds the shortest round trip that visits every city once and returns to the start. Use it when given city coordinates or distances and asked for the optimal tour.
---

# Shortest tour

## Goal

Find the shortest closed tour that visits every city exactly once and returns to the first city. Any starting city is allowed, and either direction around the tour is equally fine.

## Data

The case message lists every city with an id and a center. It also gives the whole-number distance between every pair of cities. Use those given distances as the source of truth. Do not recompute distances from the centers; the distance table is authoritative.

## Tour

A tour is an ordered list of all city ids, each used exactly once. The first id is the starting city, and the tour ends by returning from the last city back to the first, so do not repeat the first id at the end.

## Length

Add the given distance between consecutive cities in the order, then add the given distance from the last city back to the first. The total is the tour's real length. It is a whole number; do not round it.

## Searching

Every case has few enough cities to enumerate all possible tours. Fix one city as the start, try every ordering of the remaining cities, and compute the length of each resulting closed tour. Keep the order with the smallest total. This automatically covers both directions and all rotations.

If several tours tie for the shortest length, any of them is acceptable.

You may use a shell or Python to enumerate and check the arithmetic.

## Final answer

Give the optimal visiting order and its total length. Keep any explanation brief.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "map": "<the map's name, exactly as the message gives it>",
  "tour": [
    <a whole number: integer>
  ],
  "length": <a whole number: integer>
}
```

Its fields:

- `map` (text): The map's name, exactly as the message gives it
- `tour` (list): The cities in visiting order, each exactly once, e.g. [1, 4, 2, 5, 3]; the tour returns from the last city to the first, so the first is not repeated at the end
- `length` (whole number): The tour's total length
