---
name: find-deadline
description: Finds a due date by counting a requested number of business days forward, excluding weekends and applicable public holidays. Use when asked for such a date.
---

# Find deadline

## Objective

Determine the date of the Nth business day after a given start date. The start date itself never counts; begin with the day after it. The country is one of US, CA, GB, DE, FR, CH, AU, or NZ. An optional region may also be supplied, such as `DE-BY` or `US-CA`; if no region is supplied, only nationwide holidays apply.

## Counting business days

- N is between 1 and 30.
- A business day is Monday through Friday that is not an applicable public holiday.
- Saturdays and Sundays are never counted.
- A public holiday that falls on Saturday or Sunday changes nothing.
- Walk forward one day at a time from the day after the start date.
- Count each day that is a business day. Stop when N business days have been counted; that day is the deadline.

## Applicable public holidays

Use the Nager.Date public holiday data for the country and year.

A holiday entry applies only if its type includes `"Public"`. Entries whose type is only Bank, Optional, School, Authorities, or Observance do not apply.

An entry applies when it is nationwide, or when its region list includes the supplied region. If no region is supplied, only nationwide entries apply.

If the same date has multiple entries, it applies if any of its entries satisfies the rules above.

## Holiday data lookups

Fetch the holiday list for the start date's year. If the counting could cross into the next year, also fetch the next year's holiday list. Each fetch is one lookup. Use your own shell or Python tools to fetch data, work with dates, and compute hashes.

## Receipt file

Create a directory named `holidays`, and inside it create `receipts.jsonl`. Append one line per lookup, in the order the lookups were made.

Each line is a JSON object with exactly these keys:

- `call`: the lookup number, starting at 1 for the first lookup, then 2, and so on.
- `country`: the country code used in that lookup.
- `year`: the year used in that lookup.
- `list_sha256`: the SHA256 hash of the compact JSON array of the applicable holiday dates for that year, after filtering by the rules above, sorted ascending by date.
- `prev`: the `sha256` value from the previous line, or an empty string `""` on the first line.
- `sha256`: the SHA256 hash of the raw response received from Nager.Date for that lookup.

The file must contain one JSON object per line, with no extra keys.

## Skipped holidays

During the counting, record the dates that are applicable public holidays and fall on a weekday after the start date and before the deadline. Keep these dates in chronological order, oldest first. If there are none, the list is empty.

Report the deadline as a date in `YYYY-MM-DD`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "deadline": "<the date of the Nth business day, YYYY-MM-DD>",
  "skipped_holidays": [
    "<string>"
  ]
}
```

Its fields:

- `deadline` (text): The date of the Nth business day, YYYY-MM-DD
- `skipped_holidays` (list): The dates of the applying holidays that fell on a weekday between the start and the deadline

List `skipped_holidays` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
