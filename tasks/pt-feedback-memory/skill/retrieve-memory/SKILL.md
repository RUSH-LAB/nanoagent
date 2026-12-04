---
name: retrieve-memory
description: Pick which past trade-feedback memories a trading agent should recall for a new decision, scored by profile, symbol and regime match, leaving out expired and unresolved ones.
---

# Retrieve feedback memories

You get a store of memories (each with an id, investor profile, ticker symbol, market regime, when the decision was observed, when its outcome was resolved, and an audited utility from -100 to 100), plus a query: a profile, a symbol, a regime, a cutoff time, a lifetime in days (the TTL) and how many memories to return at most (k).

Timestamps are UTC, written like `2026-10-05T21:00:00Z`; compare them to the second.

## Which memories are eligible

- An unresolved memory (no resolution time) is never eligible.
- The outcome must be known by the cutoff: a memory resolved after the cutoff is left out. One resolved exactly at the cutoff counts.
- It must not have expired: it is eligible only if it was resolved no more than TTL days (TTL × 24 hours) before the cutoff. Exactly TTL days before still counts; one second more does not.

## Score

Score each eligible memory: 4 if its profile matches the query's, plus 2 if its symbol matches, plus 1 if its regime matches (exact text matches). A memory scoring 0 is never returned.

## Ranking

Rank by score, highest first; then by utility, highest first; then by resolution time, most recent first; then by id in A to Z order. Return the first k (all of them if fewer; none if k is 0).

## The reply

End the reply with one line per returned memory, in rank order, then the count:

```
Hit: mem-7 (score 7)
Hit: mem-2 (score 6)
Hits: 2
```

If nothing is returned, write only `Hits: 0`.
