---
name: find-concerts
description: Finds Houston concerts in a date range and lists each artist by first show, most-listened-to first. Use it when asked who is playing in Houston between two dates.
---

# Find concerts

## Job

You are given a set of concert data from Houston. It covers two dates that were requested; both dates are included. For every distinct headliner with any show in that range, the data already gives one row with the headliner's all-time Last.fm listener count and the date and venue of that headliner's first show in the range. The rows are already limited to the top 20 and ordered by listener count, most first, with ties in alphabetical order by artist name. Reproduce the supplied data exactly.

## Rules

- Use only the data given in the message; do not calculate, fetch, or change anything.
- Copy the first day searched and the last day searched exactly as given.
- Copy the covered date range exactly as given.
- Copy the number of distinct headliners exactly as given. That number counts all headliners in the range before the 20-row cut, so it may be larger than the number of rows.
- Copy every concert row exactly: the artist's name, the listener count, the first show's date, and the venue. Keep the same row order.
- Do not re-sort, drop, add, merge, or reword any row or value.
- If the supplied list of concerts is empty, keep it empty and copy the distinct-headliner count as 0.
- Keep listener counts as whole numbers; do not round, abbreviate, or otherwise change how they are written.
- Keep dates as YYYY-MM-DD.
- Copy names and values character for character, including capitals, punctuation, and spacing.
- The tie-break and the top-20 cutoff are already applied in the supplied rows; do not apply them again.
- The first show was already chosen for each artist by earliest date, then earliest start time, with an unannounced start time last. Use the date and venue already in that row.

## Working with the data

- You may use a shell, Python, or other tools of your own to help copy or check the supplied values.
- Do not use any other source for the values; only the data in the message matters.
- Produce the answer from the supplied data alone, in the same order the rows appear, with no extra explanation.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "start_date": "<the first day searched, exactly as given>",
  "end_date": "<the last day searched, exactly as given>",
  "window": {
    "start": "<the first Houston local date the snapshot covers, YYYY-MM-DD>",
    "end": "<the last Houston local date the snapshot covers, YYYY-MM-DD (30 days after start)>"
  },
  "total_artists": <a whole number: how many artists headline a Houston show in the range, before the cut to 20>,
  "concerts": [
    {
      "artist": "<the headliner, as SeatGeek names them>",
      "listeners": <a whole number: the artist's Last.fm listener count (all-time unique listeners, Last.fm's popularity figure)>,
      "date": "<the date of the artist's first show in the range, YYYY-MM-DD>",
      "venue": "<the venue of that show>"
    }
  ]
}
```

Its fields:

- `start_date` (text): The first day searched, exactly as given
- `end_date` (text): The last day searched, exactly as given
- `window` (object): The dates the snapshot covers
  - `start` (text): The first Houston local date the snapshot covers, YYYY-MM-DD
  - `end` (text): The last Houston local date the snapshot covers, YYYY-MM-DD (30 days after start)
- `total_artists` (whole number): How many artists headline a Houston show in the range, before the cut to 20
- `concerts` (list): One row per artist, the top 20 by Last.fm listeners (most first, ties alphabetically by artist), each with their first show in the range; [] when no show falls in the range
  - `artist` (text): The headliner, as SeatGeek names them
  - `listeners` (whole number): The artist's Last.fm listener count (all-time unique listeners, Last.fm's popularity figure)
  - `date` (text): The date of the artist's first show in the range, YYYY-MM-DD
  - `venue` (text): The venue of that show
