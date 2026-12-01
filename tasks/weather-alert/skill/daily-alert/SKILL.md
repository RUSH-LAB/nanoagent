---
name: daily-alert
description: Finds cities whose local day meets weather threshold conditions and reports their values in requested units. Use when given a date, conditions, and city weather data.
---

# Daily alert

## Job

For a given date, threshold conditions, and list of cities, find every city whose local calendar day meets the conditions. Examine every city. Report alert cities and unavailable cities.

## Conditions

A condition names one of the day's highest temperature, lowest temperature, total precipitation, highest wind speed, or mean relative humidity, followed by a comparison operator and a threshold number in the requested units. The operator is `>=`, `>`, `<=` or `<`.

With match "all", require every condition to hold for the city. With match "any", require at least one condition to hold.

## Local day and data

Each city's day is its local calendar day: the period from one local midnight to the next. It is shorter when clocks go forward, longer when clocks go back, and the usual length otherwise. The daily values already describe that whole local day.

If the data says a value for any variable used by any condition is missing, that city is unavailable with those variables and is never an alert, whatever its other values.

## Conversion, arithmetic, and rounding

Use exact arithmetic with Decimal or Fraction; never use binary floating point.

Convert each metric daily value to the requested unit using the exact standard conversion relation between the units. Humidity is already in percent and is not converted. Compare the exact converted value against the threshold.

Round reported values to one decimal place, half up. The rounded value is only for reporting; it does not determine whether a condition holds.

## Report file

Write the report to `weather-alert/<date>.json`, where `<date>` is the date string from the task. Create the directory if needed. The JSON object has exactly these keys:

- `date`: the date string.
- `alerts`: a list, or `[]` if no city qualifies. Each alert object has:
  - `city`: the city's name.
  - `values`: an object with one entry per variable used by the conditions. The key is the variable name as it appears in the condition (for example, `max_temp` for the highest temperature and `wind` for the highest wind speed); the value is the converted value rounded to one decimal place, half up.
  - `matched`: a list of the condition strings, exactly as given, that hold for the city.
- `unavailable`: a list, or `[]` if none. Each unavailable-city object has:
  - `city`: the city's name.
  - `variables`: a list of the unavailable variables, using the same variable names as in the conditions.

List `alerts` and `unavailable` sorted by city name, A to Z (plain character order, as Python's sorted() gives). List each alert's `matched` and each unavailable city's `variables` in the order the conditions are given.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{}
```

Its fields:


