---
name: error-hotspot
description: Find the endpoint behind a spike of 5xx server errors in a web access log export, with exact counts, and say whether it is a high-traffic endpoint.
---

# Find the endpoint behind the 5xx errors

An on-call engineer attaches an access log export from the load balancer and asks which endpoint the server errors come from, and whether that endpoint is a high-traffic one.

## The log

CSV with the header `ts,client_ip,user_id,endpoint,status,latency_ms`, one request per row: `endpoint` is the path served and `status` the HTTP status code.

## The rule

1. **Server errors are 5xx.** A response counts as a server error when its status is 500 to 599: 500, 502, 503 and 504 all count. 4xx responses (404, 429 and the rest) are client errors and never count.
2. **The hotspot** is the endpoint that served the most 5xx responses. Count every row exactly; don't sample or estimate.
3. **High traffic.** The engineer gives the line, usually 10% of requests. The endpoint is high traffic when its share of **all** requests in the log, whatever their status, is at or above that line. Its share of the errors is a different thing and decides nothing here.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then four lines: `Endpoint: ` and the endpoint's path; `Endpoint 5xx: ` and the number of 5xx responses it served; `All 5xx: ` and the number of 5xx responses in the whole log; `High traffic: ` and `yes` or `no`; then `</answer>` on a line of its own.
