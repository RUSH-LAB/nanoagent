---
name: plan-route
description: Find the fastest transit route between two stations from the agency's GTFS schedule feed, avoiding any stations that are closed.
---

# Plan the fastest route

## The schedule feed

Transit agencies publish their schedules as a GTFS feed, a zip of CSV text files. `stops.txt` names each station (`stop_id`, `stop_name`), `routes.txt` the lines, `trips.txt` each run of a line, and `stop_times.txt` the stations each trip calls at, in `stop_sequence` order, with its `arrival_time` and `departure_time`. A ride between two neighbouring stations takes the minutes from a trip's departure at one to its arrival at the next. Plan on these ride times alone: ignore the clock times of the departures and any waiting, and count changing lines as taking no extra time.

## The route

The fastest route is the one with the fewest total minutes, not the fewest rides: search the whole network as Dijkstra's algorithm does. A route never passes through a closed station, not even to change lines, and never visits a station twice. When the closures (or the network itself) leave no way from start to goal, say so; never suggest walking or another mode the feed does not run.

If several routes are equally fast, give any one of them.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own:

```
<answer>
Minutes: <total minutes>
Route: <start> > <station> > ... > <goal>
</answer>
```

The route names every station from start to goal, as `stops.txt` spells them, separated by ` > `. When no route exists, the only line is `Route: none`.
