---
name: find-cities
description: Find which cities in a list met a weather threshold (a high, a low or precipitation) on a past day, from Open-Meteo's historical weather archive.
---

# Which cities met a weather threshold on a past day

You get a past day and a threshold on one measure: the day's high temperature, its low temperature, or its precipitation. Look the values up in Open-Meteo's historical weather archive, the same source our weather desk uses.

## The cities

"Our cities" are the weather desk's list below, measured at these coordinates. When the person attaches their own list instead (a CSV with columns `city`, `country`, `latitude` and `longitude`), use only the cities and coordinates in it.

| City | Country | Latitude | Longitude |
|---|---|---|---|
| Amsterdam | Netherlands | 52.37 | 4.90 |
| Athens | Greece | 37.98 | 23.73 |
| Auckland | New Zealand | -36.85 | 174.76 |
| Bangkok | Thailand | 13.76 | 100.50 |
| Beijing | China | 39.90 | 116.41 |
| Berlin | Germany | 52.52 | 13.40 |
| Buenos Aires | Argentina | -34.60 | -58.38 |
| Cairo | Egypt | 30.04 | 31.24 |
| Cape Town | South Africa | -33.92 | 18.42 |
| Chicago | United States | 41.88 | -87.63 |
| Delhi | India | 28.61 | 77.21 |
| Dubai | United Arab Emirates | 25.20 | 55.27 |
| Hong Kong | China | 22.32 | 114.17 |
| Honolulu | United States | 21.31 | -157.86 |
| Istanbul | Turkey | 41.01 | 28.98 |
| Jakarta | Indonesia | -6.21 | 106.85 |
| Lagos | Nigeria | 6.52 | 3.38 |
| Lima | Peru | -12.05 | -77.04 |
| London | United Kingdom | 51.51 | -0.13 |
| Los Angeles | United States | 34.05 | -118.24 |
| Madrid | Spain | 40.42 | -3.70 |
| Mexico City | Mexico | 19.43 | -99.13 |
| Moscow | Russia | 55.76 | 37.62 |
| Mumbai | India | 19.08 | 72.88 |
| Nairobi | Kenya | -1.29 | 36.82 |
| New York | United States | 40.71 | -74.01 |
| Paris | France | 48.86 | 2.35 |
| Rome | Italy | 41.90 | 12.50 |
| San Francisco | United States | 37.77 | -122.42 |
| Santiago | Chile | -33.45 | -70.67 |
| Sao Paulo | Brazil | -23.55 | -46.63 |
| Seattle | United States | 47.61 | -122.33 |
| Seoul | South Korea | 37.57 | 126.98 |
| Shanghai | China | 31.23 | 121.47 |
| Singapore | Singapore | 1.35 | 103.82 |
| Stockholm | Sweden | 59.33 | 18.07 |
| Sydney | Australia | -33.87 | 151.21 |
| Tokyo | Japan | 35.68 | 139.69 |
| Toronto | Canada | 43.65 | -79.38 |
| Vancouver | Canada | 49.28 | -123.12 |

## The archive

Query `https://archive-api.open-meteo.com/v1/archive` with:

- `latitude` and `longitude`: the cities' coordinates exactly as the list gives them, comma-separated in the same order (one request covers every city; the answer is a list in that order);
- `start_date` and `end_date`: the day, as `YYYY-MM-DD`;
- `daily=temperature_2m_max,temperature_2m_min,precipitation_sum`;
- `timezone=auto`, so each city's values cover its own local calendar day.

The measures are `temperature_2m_max` for the day's high (°C), `temperature_2m_min` for its low (°C) and `precipitation_sum` for its precipitation (mm). Precipitation means rain and snow together, so use `precipitation_sum`, never `rain_sum`, even when the person says "rain". Take each value exactly as the archive gives it, without rounding. The archive is free; if it ever answers that you are making too many requests, wait a minute and try again.

## The threshold

"At least", "or more", "reached" and "or above" include the threshold itself: a city whose value equals it qualifies. So do "at most", "or below" and "or less". A frost is a low of 0°C or below. Only the cities in the list count.

## Output format

End your reply with the qualifying cities inside `<answer>` and `</answer>`, one line per city, each written `city: value`, for example `Bangkok: 34.6`. The city is its name as the list gives it, and the value is the archive's number without a unit. For a threshold the value must reach or exceed, list the highest value first; for one it must stay at or under, list the lowest first; cities with equal values go in alphabetical order. When no city qualifies, the block holds the single line `none`. Nothing else goes inside the block.
