---
name: find-cities
description: Finds major world cities whose weather on a past date met a given threshold. Use it when asked which cities matched a temperature or precipitation condition.
---

# Find cities

## Goal

Find the major world cities, from the supplied list, whose weather on the given past day met the given threshold.

## Inputs

The case gives:
- the day to check;
- the weather measure to use: maximum temperature in degrees Celsius, minimum temperature in degrees Celsius, or precipitation in millimetres;
- whether the condition is at least or at most;
- the threshold, in the same unit as the measure;
- the list of cities to consider, with their city and country names.

## Weather values

Use the weather values supplied for the given day. Each city's weather is for its own local calendar day. Use the values exactly as supplied: do not round, convert, average, or estimate them. Compare values numerically. Use only the values supplied for this case; do not infer weather from the city's name, location, or typical climate.

If the case data says the day is not over everywhere yet, stop and do not submit an answer.

## Selection

- A value exactly equal to the threshold qualifies.
- For at least, select a city when its measure is greater than or equal to the threshold.
- For at most, select a city when its measure is less than or equal to the threshold.
- Include only cities from the supplied list.
- Use city and country names exactly as supplied.
- Keep the day, measure, comparison, and threshold exactly as supplied.

## Ordering

List the selected cities from most extreme to least extreme:
- for at least, highest measure value first;
- for at most, lowest measure value first.

If two cities have the same measure value, order them alphabetically by city name.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "date": "<the day, as given>",
  "measure": "<one of temperature_max_c, temperature_min_c, precipitation_mm>",
  "comparison": "<one of at_least, at_most>",
  "threshold": <a number: the threshold, as given>,
  "cities": [
    {
      "city": "<the city's name>",
      "country": "<the city's country>",
      "value": <a number: number>
    }
  ]
}
```

Its fields:

- `date` (text): The day, as given
- `measure` (one of `temperature_max_c`, `temperature_min_c`, `precipitation_mm`): The measure, as given
- `comparison` (one of `at_least`, `at_most`): The comparison, as given
- `threshold` (number): The threshold, as given
- `cities` (list): Every listed city whose measure meets the threshold, most extreme first (highest for at_least, lowest for at_most), ties by city
  - `city` (text): The city's name
  - `country` (text): The city's country
  - `value` (number)
