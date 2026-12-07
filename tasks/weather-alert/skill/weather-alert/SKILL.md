---
name: weather-alert
description: Check which cities met someone's weather conditions (high, low, rain, wind, humidity) on a past day, from Open-Meteo's ERA5 weather archive, with each city's values in their units.
---

# Which cities met the weather conditions on a past day

Someone names some cities, a past day and one or more weather conditions (a high of 95°F or more, wind of 25 mph or more, an inch of rain, average humidity of 90%...), and asks which cities met them. Look the weather up in Open-Meteo's archive, the ERA5 reanalysis our team always uses.

## The data

1. **Where.** Find each city with Open-Meteo's geocoding API, `https://geocoding-api.open-meteo.com/v1/search?name=<city>&count=1`: use its first result's `latitude`, `longitude` and `timezone`.
2. **The hours.** Query `https://archive-api.open-meteo.com/v1/archive` with the city's `latitude` and `longitude`, `models=era5`, `hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m`, `timezone=GMT`, and `start_date` and `end_date` the day before and the day after the day asked about (UTC hours, in °C, %, mm and km/h). Pause about a second between requests.
3. **The city's own day.** Convert each hour to wall-clock time in the city's time zone and keep the hours whose local date is the day asked about. That is 24 hours, but 23 on the day the clocks go forward and 25 on the day they go back. Never use the UTC day, and never one fixed offset for the whole day.

## The day's values

- **high** and **low**: the highest and lowest hourly temperature of the local day.
- **rain**: the day's precipitation total, rain and snow together (`precipitation`, summed).
- **wind**: the highest hourly wind speed.
- **humidity**: the mean of the hourly relative humidity over the local day's hours.

If a value the conditions need has a missing hour on that day, the city can't be judged: say so and leave it out of the answer.

## The conditions

Convert exactly, in fractions or decimals, never binary floats: °F = °C × 9/5 + 32; mph = km/h ÷ 1.609344; m/s = km/h ÷ 3.6; inches = mm ÷ 25.4; humidity stays in %. Test each condition against the **exact, unrounded** converted value: 40.2 km/h is 24.979 mph, which is not 25 mph or more, though it rounds to 25.0. "At least" and "or more" include the number itself; "below" and "above" don't. When the person asks for all of their conditions, a city must meet every one; when any of them will do, one is enough.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per city that meets the conditions, in the order the person named the cities: the city's name as they wrote it, `: `, then each measure the conditions use, in the order high, low, rain, wind, humidity, as its word and its value in the person's units rounded to one decimal with halves going up (57.25 is 57.3), separated by `, ` (for example `Phoenix: high 95.0, humidity 51.9`). If no city meets them, the single line `none`. Then `</answer>` on a line of its own.
