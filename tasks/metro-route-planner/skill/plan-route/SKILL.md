---
name: plan-route
description: Find the fastest transit route between two stations from the agency's ride-time table, avoiding any stations that are closed.
---

# Plan the fastest route

## The ride-time table

The agency publishes its ride times as a table with columns From, To, Line, Minutes: one row per ride between two neighbouring stations. Every ride runs both ways, in the same minutes, although the table lists it once. Transfers between lines take no extra time.

## The route

The fastest route is the one with the fewest total minutes, not the fewest rides: search the whole network as Dijkstra's algorithm does. A route never passes through a closed station, not even to change lines, and never visits a station twice. When the closures (or the network itself) leave no way from start to goal, say so; never suggest walking or another mode the table does not list.

If several routes are equally fast, give any one of them.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own:

```
<answer>
Minutes: <total minutes>
Route: <start> > <station> > ... > <goal>
</answer>
```

The route names every station from start to goal, as the table spells them, separated by ` > `. When no route exists, the only line is `Route: none`.
