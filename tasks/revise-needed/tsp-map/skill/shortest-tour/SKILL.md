---
name: shortest-tour
description: Find the shortest round trip from a starting point through a handful of places and back, given their positions on a plan or grid in metres.
---

# Shortest round trip

Someone has to visit a few places, each exactly once, and come back to where they started: a drone over its waypoints, a picker through the bins, a walk between houses. They give each place's position on a flat plan or grid in metres, and you find the order with the least total distance.

## Distances

- Each leg is the straight-line distance between the two positions, rounded to the nearest whole metre (a half rounds up).
- Round every leg first, then add the rounded legs. Never add the exact distances and round the total: the two can differ by a metre or more.
- The route's length is all its legs, the last one back to the start included.

## Finding the shortest route

There are few enough places to try every order: fix the start, try every ordering of the other places, and keep one with the smallest length. Don't trust a quick rule such as always going to the nearest unvisited place next; it often misses the shortest route. If several routes tie for the shortest, any of them will do, and the route may go either way round.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: a `Route:` line naming the places in visiting order, separated by `, `, beginning and ending with the start, written exactly as the person names them, then a `Length:` line with the length in whole metres. For example:

```
<answer>
Route: Depot, Gate 2, Gate 1, Gate 3, Depot
Length: 845 m
</answer>
```
