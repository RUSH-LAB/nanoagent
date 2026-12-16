---
name: replay-rate-limits
description: Replay an API gateway request log through a multi-tier token-bucket rate limiter with exact rational arithmetic and save per-request decisions to decisions.csv.
---

# Replay a token-bucket API rate limiter

Given `policies.json` and a gateway access log `requests.jsonl`, replay every request in timestamp order through per-client token buckets, write `decisions.csv`, and report the decision totals.

## Inputs

- `policies.json` defines:
  - `default_tier`: tier name for any client not listed in `client_tiers`,
  - `exempt_routes`: list of route strings that bypass rate limiting,
  - `route_costs`: map from route string to positive integer token cost (routes not listed cost `1`),
  - `tiers`: map from tier name to `{"capacity": <int>, "refill_per_sec": "<exact decimal string>"}`,
  - `client_tiers`: map from `client_id` to tier name.
- `requests.jsonl` has one JSON object per nonblank line with `req_id`, `ts_ms` (integer UTC epoch milliseconds), `client_id`, `route`, and `method`.

## Replay rules

1. **Order**: Sort all requests by `ts_ms` ascending, preserving their original line order in `requests.jsonl` whenever two requests have the same `ts_ms` (stable sort).
2. **Duplicates**: Track every `req_id` already processed (regardless of its earlier decision). If a `req_id` appears again later in the sorted order, mark it `duplicate` and do not touch any token bucket.
3. **Exemptions**: Otherwise, if `method` is `OPTIONS` (case-insensitive) or `route` is in `exempt_routes`, mark it `exempt` and do not create or modify the client's bucket.
4. **Token bucket (exact arithmetic)**: Use exact rational arithmetic (`Fraction` or `Decimal`) — never binary floats:
   - Determine the client's tier from `client_tiers` (or `default_tier` if absent) and the request's `cost` from `route_costs` (or `1` if absent).
   - On a client's **first** non-duplicate, non-exempt request, initialize its bucket to full capacity (`tokens = capacity`, `last_ts_ms = ts_ms`).
   - On every later non-duplicate, non-exempt request for that client, first refill:
     `tokens = min(capacity, tokens + ((ts_ms - last_ts_ms) / 1000) * refill_per_sec)`
     and update `last_ts_ms = ts_ms`.
   - If `tokens >= cost`, mark the request `allowed` and subtract `cost` (`tokens = tokens - cost`).
   - If `tokens < cost`, mark the request `rejected` and **do not subtract any tokens** (keep the refilled balance).

## Output format

Save `decisions.csv` in the working directory with header

```
req_id,client_id,decision
```

and one row per request in the sorted replay order, with `decision` in lowercase (`allowed`, `rejected`, `exempt`, or `duplicate`).

End your reply with `<answer>` on a line of its own, the four summary count lines below, and `</answer>` on a line of its own:

```
<answer>
Allowed: 7
Rejected: 2
Exempt: 1
Duplicate: 0
</answer>
```
