---
name: screen-news
description: Selects recent ticker-relevant news and removes syndicated duplicates at a fixed decision time. Use it when asked which news items qualify for a cutoff.
---

# Screen news

## Job

At a fixed cutoff time, choose from the supplied news snapshot the articles that are recent, relevant to the requested ticker symbols, and not future leakage. Remove syndication duplicates. The input is the complete frozen snapshot, so use only what is supplied.

## Screening rules

- Keep an article only when its publication time is within the lookback window: at or after the cutoff minus the lookback duration, and at or before the cutoff. Both endpoints are inclusive.
- Keep an article only when its availability time is at or before the cutoff. If the availability time is after the cutoff, exclude it as future leakage, even if its publication time is inside the window.
- Keep an article only when its ticker-symbol list contains at least one of the requested ticker symbols. Matching is exact and case-sensitive; do not match partial symbols or case-folded variants.

## Deduplication

Group the qualifying articles by their syndication-group identifier. For each group that has at least one qualifying article, keep exactly one article:

- the qualifying article with the earliest availability time;
- if tied, the one whose article identifier is lexicographically smallest.

## Ordering

Order the kept article identifiers by availability time ascending. If two or more have the same availability time, order them by article identifier ascending. Timestamps are canonical UTC in `YYYY-MM-DDTHH:MM:SSZ`, so ordinary string comparison gives the correct chronological order.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "selected_ids": [
    "<string>"
  ]
}
```

Its fields:

- `selected_ids` (list): Eligible IDs sorted by available_at then id after deduplication
