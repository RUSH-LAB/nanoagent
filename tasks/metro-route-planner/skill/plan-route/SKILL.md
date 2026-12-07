---
name: plan-route
description: Find the fastest transit route between two stations from the agency's GTFS schedule feed, avoiding any stations that are closed.
---

# Plan the fastest route

## The schedule feed

Transit agencies publish their schedules as a GTFS feed, a zip of CSV text files. `routes.txt` lists the lines, `trips.txt` each run of a line, and `stop_times.txt` the stops each trip calls at, in `stop_sequence` order, with its `arrival_time` and `departure_time` (`HH:MM:SS`, past `24:00:00` after midnight).

- **Stations.** `stop_times.txt` names platforms, not stations. In `stops.txt` each platform's `parent_station` is the `stop_id` of its station, and the station's own row gives the name to use. A platform's own name may differ from its station's; it is the same station.
- **Rides.** Every trip in the feed is a ride option, trains and the agency's bus bridges (`route_type` 3) alike. Two stations are neighbours when some trip calls at one and then the other; a trip calling at the same station twice in a row rides nowhere.
- **Ride times.** Trips between the same two neighbours are scheduled for different minutes at different times of day. The ride takes the minutes most of those trips take (arrival at the next station minus departure from this one, both directions together), the smaller if two counts tie.

Plan on these ride times alone: ignore the clock times of the departures and any waiting, and count changing lines as taking no extra time.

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

The route names every station from start to goal, as the stations' own rows in `stops.txt` spell them, separated by ` > `. When no route exists, the only line is `Route: none`.
