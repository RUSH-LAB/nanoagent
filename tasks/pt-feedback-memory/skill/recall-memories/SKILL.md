---
name: recall-memories
description: Pick which past trade-feedback memories a trading agent should recall for a new decision, scored by profile, symbol and regime match, leaving out expired and unresolved ones.
---

# Recalling feedback memories

A trading agent keeps a store of memories of past decisions, `memories.csv`: each with an `id`, the investor `profile`, the ticker `symbol`, the market `regime`, when the decision was observed (`observed_at`), when its outcome was resolved (`resolved_at`, empty while unresolved) and an audited `utility` from -100 to 100. For a new decision the person gives a query: a profile, a symbol, a regime, a cutoff time, a lifetime in days (the TTL) and how many memories to return at most.

The store's timestamps are UTC, written like `2026-10-05T21:00:00Z`; compare them to the second. The person may give the cutoff in local time: New York time is UTC−4 from the second Sunday of March to the first Sunday of November and UTC−5 otherwise, so 5pm New York time on October 5 is `21:00:00Z`.

## Which memories are eligible

- An unresolved memory is never eligible.
- The outcome must be known by the cutoff: a memory resolved after the cutoff is left out. One resolved exactly at the cutoff counts.
- It must not have expired: it is eligible only if it was resolved no more than TTL days (TTL × 24 hours) before the cutoff. Exactly TTL days before still counts; one second more does not.

## Score

Score each eligible memory: 4 if its profile matches the query's, plus 2 if its symbol matches, plus 1 if its regime matches (exact text matches). A memory scoring 0 is never returned.

## Ranking

Rank by score, highest first; then by utility, highest first; then by resolution time, most recent first; then by id in A to Z order. Return the first ones up to the number asked for (all of them if fewer).

## Output format

End your reply with `<answer>` on a line of its own, then one line per returned memory in rank order, `Hit: ` with its id and its score as `Hit: mem-7 (score 7)`, then `Hits: ` and how many were returned, then `</answer>` on a line of its own:

```
<answer>
Hit: mem-7 (score 7)
Hit: mem-2 (score 6)
Hits: 2
</answer>
```

If nothing is returned, the block holds only `Hits: 0`.
