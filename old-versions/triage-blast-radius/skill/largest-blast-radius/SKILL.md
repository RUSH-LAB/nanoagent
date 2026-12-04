---
name: largest-blast-radius
description: From a web access log, find the endpoint whose 5xx errors reached the most distinct users, with HyperLogLog estimates of those users and of all affected users.
---

# Largest blast radius

The access log is a CSV with the header `ts,client_ip,user_id,endpoint,status,latency_ms`. The endpoints are `/api/search`, `/api/products`, `/api/cart`, `/api/login`, `/api/checkout`, `/api/profile`, `/api/reviews` and `/api/health`.

## Which endpoint

A row is a server error when its status starts with `5`. For each endpoint, collect the distinct `user_id`s of its server-error rows. The endpoint with the most distinct users has the largest blast radius (count exactly when choosing it).

## The numbers we report

We report user counts as HyperLogLog estimates at precision 12, so they match our dashboards. Compute them exactly like this:

1. Take the `user_id` of every matching row (duplicates included; the sketch absorbs them).
2. Hash each value: the BLAKE2b digest of its UTF-8 bytes with an 8-byte digest size, read as a big-endian unsigned 64-bit integer.
3. With p = 12, m = 2^12 = 4096 registers, all starting at 0. The register index is the top 12 bits of the hash; the remaining 52 bits are `rest`. The rank is 52 − bit_length(rest) + 1 (so 53 when rest is 0). Each register keeps the largest rank it sees.
4. Raw estimate = α · m² / Σ 2^(−register), with α = 0.7213 / (1 + 1.079 / m).
5. If the raw estimate ≤ 2.5 · m and some registers are still 0, use m · ln(m / zeros) instead, where zeros is the count of zero registers.
6. Round to the nearest integer (Python's `round`). An empty set estimates 0.

Report two estimates: the winning endpoint's server-error users, and the server-error users over every endpoint together (one sketch over all 5xx rows, not a sum of the endpoints).

## Result

End the reply with exactly these lines:

```
Endpoint: <endpoint>
Affected users: <that endpoint's estimate>
Total affected users: <estimate over all endpoints>
```
