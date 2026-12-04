---
name: find-error-hotspot
description: Find the endpoint behind an access log's 5xx errors, how many errors it served, and whether it carries at least 10% of all traffic.
---

# Find the error hotspot

The access log is a CSV with the header `ts,client_ip,user_id,endpoint,status,latency_ms`, one request per row.

## Steps

1. Server errors: the rows whose status starts with `5`. Their count is the total number of server errors.
2. Count the server-error rows per endpoint (a Misra-Gries pass with 50 counters, which over these few endpoints is an exact count).
3. A hotspot must hold at least 18% of the server errors ((0.2 − 0.02) × total). Among those, the hotspot is the endpoint with the most server errors; on a tie, the alphabetically first endpoint. If no endpoint reaches 18%, say there is no clear hotspot.
4. Count every row per endpoint, whatever its status. The hotspot is busy when its request count is at least 10% of all rows in the log.

## Result

End the reply with exactly these lines:

```
Endpoint: <hotspot endpoint>
Server errors: <total 5xx rows in the log>
Endpoint errors: <5xx rows of that endpoint>
At least 10% of traffic: <yes or no>
```
