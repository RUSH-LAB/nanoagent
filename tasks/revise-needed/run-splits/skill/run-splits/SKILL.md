---
name: run-splits
description: Work out a run's distance, moving time and per-kilometre or per-mile splits from the GPX file a running watch or app exports.
---

# Splits from a GPX run

Running watches and apps (Garmin, Strava, Coros, Apple Watch through an exporter) export a run as a GPX file: a `<trk>` with one or more `<trkseg>`, each a list of `<trkpt lat="..." lon="...">` points with a `<time>` (UTC, sometimes with fractions of a second) and often `<ele>` and heart rate extensions. When the watch is paused, it starts a new `<trkseg>`. A run can also come as several GPX files, for example when a watch ran out of battery and the runner started a new activity: treat them as one run, in time order.

## How to measure

- **Distance** between two consecutive points of the same segment is the great-circle (haversine) distance on a sphere of radius 6,371,000 m. Elevation is ignored.
- **Pauses don't count.** Between the last point of one segment (or file) and the first point of the next, neither the time nor the distance counts.
- **Moving time** is the sum, over segments, of the time from the segment's first point to its last.
- **Units** are kilometres (1000 m) unless the person asks for miles (1609.344 m).
- **Split k** ends at the moment the run's distance reaches k units. That moment is found by straight-line interpolation in time between the two points either side of it. A split's time is the moving time between its start and its end.
- **The last, partial split** is what is left after the last whole unit, if it is at least 0.01 units: its distance and its moving time.
- **The fastest split** is the whole split with the shortest time. The partial split never counts.

Keep full precision throughout and round only what you write.

## Output format

End your reply with `<answer>`, the lines below, then `</answer>`, each on a line of its own:

```
<answer>
Distance: 10.23 km
Moving time: 52:14
Split 1: 5:12
Split 2: 5:03
...
Split 10: 5:20
Last: 0.23 km, 1:10
Fastest: Split 2
</answer>
```

- `Distance` has two decimals and the unit used (`km` or `mi`).
- Times are rounded to the nearest second and written `m:ss`, or `h:mm:ss` from one hour up.
- One `Split k` line per whole unit, in order. Then the `Last` line, left out if there is no partial split. Then `Fastest`.
