---
name: plan-route
description: Finds the fastest route between two transit stops while avoiding closed stops. Use it when given a stop network and a list of closed stops.
---

# Plan route

## Goal

Given the starting stop, the goal stop, all stops, the travel time in minutes for each direct connection (each connection works both ways), and the set of closed stops (which never includes the start or the goal), find the fastest route from start to goal that uses only open stops and does not repeat any stop.

## Input

- A list of all stops and their connections: each connection is given as a pair of stops with a travel time in minutes.
- The start stop and the goal stop.
- The list of stops that are closed.

## Output

- A flag indicating whether a valid route exists.
- The ordered list of stops from start to goal if it exists; otherwise an empty list.
- The total travel time in whole minutes; use 0 when no route exists or when start equals goal.

## Rules

- The route must begin at the start stop and end at the goal stop.
- All intermediate stops (and the start and goal themselves, though they are never closed) must not be in the closed list.
- The route must not visit any stop more than once.
- If the start and goal are the same stop, the route is that single stop and the total time is 0 minutes.
- If no route exists that avoids the closed stops, the result is unreachable: empty list and 0 minutes.

## Method

1. **Build the graph**: Treat each connection as an undirected edge with a positive travel time.
2. **Apply Dijkstra's algorithm**:
   - Use a priority queue to always expand the stop with the smallest known total time.
   - Start with the start stop at total time 0.
   - For each neighbor of the current stop, if that neighbor is open (not in the closed list) and the new total time is smaller than any previously recorded time, update the record and set the current stop as the predecessor.
3. **Continue** until the goal is extracted or no more stops remain.
4. **Reconstruct the path**: Follow the predecessors from the goal back to the start, then reverse to get the route from start to goal.
5. **Verify the path**:
   - Check that every stop except possibly the start and goal is not in the closed list.
   - Confirm that no stop appears more than once in the route.
   - Sum the travel times along the consecutive stops; the sum must equal the computed total time from Dijkstra.

## Edge Cases

- If start equals goal, return `[start]` and 0 minutes.
- If the goal is unreachable because all paths require passing through a closed stop, return unreachable with an empty route and 0 minutes.

## Implementation Notes

- You have the full graph data in the problem description; you may use any computational tools (e.g., Python, shell) to perform the search.
- All travel times are given as whole numbers; no rounding is needed. Use them as provided.
- If multiple fastest routes exist, any one of them is acceptable.

## Verification

Before finalizing your answer, manually double-check the route:
- Every stop between the start and the goal is open.
- No stop is repeated.
- The total minutes equals the sum of the individual ride times along the route.

This ensures your result is a valid fastest route.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reachable": <true or false: whether the goal can be reached without a closed stop>,
  "stops": [
    "<string>"
  ],
  "minutes": <a whole number: its total minutes; 0 when unreachable>
}
```

Its fields:

- `reachable` (true or false): Whether the goal can be reached without a closed stop
- `stops` (list): The fastest route, start to goal; empty when unreachable
- `minutes` (whole number): Its total minutes; 0 when unreachable
