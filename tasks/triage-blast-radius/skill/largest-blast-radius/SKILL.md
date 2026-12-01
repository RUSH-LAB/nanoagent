---
name: largest-blast-radius
description: Picks the endpoint whose 5xx errors reached the most distinct users, from given per-endpoint estimates, with its count and the total. Use it for blast-radius triage.
---

# Largest blast radius

## Task  
Given an access log and the counts of distinct users who received 5xx errors for each endpoint, find the endpoint whose 5xx errors reached the most distinct users. Then report that endpoint and its count, along with the count of distinct users who received 5xx errors across all endpoints combined.

## Inputs  
- An access log file with one row per request. Each row includes a user identifier and an HTTP status code.  
- For each of the eight listed endpoints, a number: the estimated count of distinct users who had at least one 5xx response on that endpoint.  
- One more number: the estimated count of distinct users who had at least one 5xx response on any endpoint (the total).  

All counts are whole numbers (they may be estimates, but they are given as integers).

## Steps  
1. Review the eight endpoint names provided in the case.  
2. For each endpoint, note its given distinct‑user count for 5xx responses.  
3. Choose the endpoint with the **largest** count.  
   - If two or more endpoints share the same largest count, any of them is acceptable.  
4. Record that endpoint’s name and its count as the “affected estimate”.  
5. Use the given total count (all endpoints combined) as the “total affected estimate”.  
6. The access log file path is supplied in the case; keep it unchanged.

## Rules  
- Do not recompute or modify the given counts – use them exactly as provided.  
- The counts are whole numbers; no rounding is needed.  
- The “affected estimate” is the count for the chosen endpoint, and the “total affected estimate” is the combined count.  
- There is no need to inspect the log file or calculate anything yourself; the numbers are already supplied.  
- If the case presents the endpoints in a particular order, that order is irrelevant to the decision.

## Output  
Provide the requested fields: the file path, the chosen endpoint, the affected estimate, and the total affected estimate.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "file": "<the access log generated for the seed and request count, traffic/traffic-<seed>-<requests>.csv>",
  "endpoint": "<the endpoint whose 5xx responses reached the most distinct users>",
  "affected_estimate": <a whole number: integer>,
  "total_affected_estimate": <a whole number: integer>
}
```

Its fields:

- `file` (text): The access log generated for the seed and request count, traffic/traffic-<seed>-<requests>.csv
- `endpoint` (text): The endpoint whose 5xx responses reached the most distinct users
- `affected_estimate` (whole number)
- `total_affected_estimate` (whole number)
