---
name: incident-blast-radius
description: Size an incident from a web access log, finding the endpoint whose server errors reached the most users and how many users got any server error.
---

# Sizing an incident's blast radius from an access log

An engineer attaches an access log export, a CSV with the columns `ts,client_ip,user_id,endpoint,status,latency_ms`, one row per request. They want to know how many people an outage touched.

## Counting

- A **server error** is any response with a 5xx status: 500, 502, 503, 504 or any other status from 500 to 599. Client errors (4xx) and successes never count.
- **Users are people, counted by `user_id`**, each once however many errors they got. Never count requests, and never count client IPs: many users share an IP, and one scraper sends a large share of all traffic.
- For each endpoint, count the distinct users who got at least one server error from it. **The widest endpoint** is the one with the most. If several tie, report all of them.
- **Users hit in all** is the number of distinct users who got a server error from any endpoint. A user hit on two endpoints is still one user, so this is not the sum of the per-endpoint counts.
- Count over the whole log you were given.

## Output format

Explain briefly, then end the reply with `<answer>`, then one `Endpoint: <endpoint>` line for the widest endpoint (one line each if several tie), then `Users hit on that endpoint: <count>`, then `Users hit in all: <count>`, then `</answer>`, each on a line of its own. Write endpoints exactly as in the log. For example:

```
<answer>
Endpoint: /api/search
Users hit on that endpoint: 120
Users hit in all: 205
</answer>
```
