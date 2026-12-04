---
name: screen-news
description: Screen a news snapshot as of a decision time, keeping only articles that were already available, recent and about the given tickers, with syndicated copies removed.
---

# Screen news as of a decision time

You get news articles (each with an id, a syndication group id shared by copies of the same story, its ticker tags, when it was published and when it first became available to us), the tickers of interest, a cutoff time and a lookback in hours.

Timestamps are UTC, like `2026-11-18T16:00:00Z`; compare them to the second.

## Keep an article only if

- it was published no earlier than the cutoff minus the lookback, and no later than the cutoff (both ends count);
- it was available no later than the cutoff (exactly at the cutoff counts; a second after is future news and must be dropped, however early it was published);
- at least one of its ticker tags is one of the tickers of interest, matched exactly, case included (`aapl` is not `AAPL`, `GOOG` is not `GOOGL`).

## Remove syndicated copies

Go through the articles in order of availability time, earliest first, with equal times in A to Z order of id. Among the articles that pass the checks above, keep only the first of each syndication group. A copy that fails a check does not count: if the earliest copy is dropped, the next copy that passes is kept.

## The reply

End the reply with one line listing the kept article ids in that same order (availability, then id), separated by commas:

```
Selected: n04, n17, n09
```

If nothing is kept, write `Selected: none`.
