---
name: find-cities
description: Find which cities in a list met a weather threshold (a high, a low or precipitation) on a past day, from Open-Meteo's historical weather archive.
---

# Which cities met a weather threshold on a past day

You get the cities, a past day and a threshold on one measure: the day's high temperature, its low temperature, or its precipitation. Look the values up in Open-Meteo's historical weather archive, the same source our weather desk uses.

## The cities

Find each city's coordinates with Open-Meteo's geocoding search, the one our desk's archive lookups are keyed to: query `https://geocoding-api.open-meteo.com/v1/search` with `name` set to the city's name as the person writes it and `count=1`, and take the `latitude` and `longitude` of that first result exactly as given. Never use coordinates from memory or another source: the archive's grid can give a different value a few kilometres away.

## The archive

Query `https://archive-api.open-meteo.com/v1/archive` with:

- `latitude` and `longitude`: the cities' geocoded coordinates exactly as found, comma-separated in the same order (one request covers every city; the answer is a list in that order);
- `start_date` and `end_date`: the day, as `YYYY-MM-DD`;
- `daily=temperature_2m_max,temperature_2m_min,precipitation_sum`;
- `timezone=auto`, so each city's values cover its own local calendar day.

The measures are `temperature_2m_max` for the day's high (°C), `temperature_2m_min` for its low (°C) and `precipitation_sum` for its precipitation (mm). Precipitation means rain and snow together, so use `precipitation_sum`, never `rain_sum`, even when the person says "rain". Take each value exactly as the archive gives it, without rounding. The archive is free; if it ever answers that you are making too many requests, wait a minute and try again.

## The threshold

"At least", "or more", "reached" and "or above" include the threshold itself: a city whose value equals it qualifies. So do "at most", "or below" and "or less". A frost is a low of 0°C or below. Only the cities the person names count.

## Output format

End your reply with the qualifying cities inside `<answer>` and `</answer>`, one line per city, each written `city: value`, for example `Bangkok: 34.6`. The city is its name as the person writes it, and the value is the archive's number without a unit. For a threshold the value must reach or exceed, list the highest value first; for one it must stay at or under, list the lowest first; cities with equal values go in alphabetical order. When no city qualifies, the block holds the single line `none`. Nothing else goes inside the block.
