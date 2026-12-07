---
name: find-quakes
description: List the earthquakes from the USGS catalog within a radius of a city, at or above a magnitude, during one calendar year in the city's local time, and name the largest and the closest.
---

# Earthquakes near a city in a year

You get a city, a year, a radius in km and a minimum magnitude. Find every qualifying quake in the USGS Earthquake Catalog and work it out in code.

## The cities

Measure from these points, and use these UTC offsets (none of these cities uses daylight saving time):

| City | Latitude | Longitude | UTC offset |
|---|---|---|---|
| Tokyo | 35.6895 | 139.6917 | +09:00 |
| Manila | 14.5995 | 120.9842 | +08:00 |
| Jakarta | -6.2088 | 106.8456 | +07:00 |
| Kathmandu | 27.7172 | 85.324 | +05:45 |
| Lima | -12.0464 | -77.0428 | -05:00 |
| Honolulu | 21.3069 | -157.8583 | -10:00 |
| Reykjavik | 64.1466 | -21.9426 | +00:00 |
| Taipei | 25.033 | 121.5654 | +08:00 |

## The catalog

Query the FDSN event service, `https://earthquake.usgs.gov/fdsnws/event/1/query`, with `format=geojson`, the city's `latitude` and `longitude`, and `starttime`, `endtime`, `maxradiuskm` and `minmagnitude`. Ask a little wider than the question (a day either side, 25 km farther, 0.1 lower) and apply the exact rules below yourself. Each feature has its event `id`, `properties.time` (milliseconds since 1970, UTC), `properties.mag` and `geometry.coordinates` (longitude, latitude, depth). Skip features without a magnitude.

## Which quakes qualify

- **The year is the city's own.** It runs from January 1 00:00 local time to the next January 1 00:00 local time. In UTC both bounds move by the offset: Tokyo's 1995 starts at 1994-12-31 15:00 UTC, Lima's at 1995-01-01 05:00 UTC. The start is included and the end is not.
- **Magnitude** at least the minimum: a 5.0 counts for a minimum of 5.0.
- **Distance** at most the radius: the great-circle distance by the haversine formula on a sphere of radius 6371.0 km, from the city's point above, rounded to 3 decimals.

## Largest and closest

The largest has the highest magnitude, and the closest the smallest distance. On a tie, take the earlier quake.

## Output format

End your reply with four lines inside `<answer>` and `</answer>`:

```
Count: 3
Quakes: us7000abcd, us7000abce, us7000abcf
Largest: us7000abce
Closest: us7000abcd
```

`Quakes` lists the event ids of every qualifying quake, oldest first, separated by commas. When none qualifies, write `Count: 0` and `none` after each of the other three labels. Nothing else goes inside the block.
