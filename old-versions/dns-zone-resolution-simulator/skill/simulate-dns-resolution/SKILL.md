---
name: simulate-dns-resolution
description: Resolves A/AAAA DNS queries from an authoritative zone into ordered resolutions, following CNAMEs and detecting loops/NXDOMAIN/NODATA. Use it when a list of DNS queries must be answered.
---

# Simulate dns resolution

## Overview

You are given DNS queries and an authoritative zone as records in the message. The zone contains only the supplied A, AAAA, and CNAME records, all inside its origin. Resolve each query from that zone only; no network access is needed. You may use a shell or Python to compute numeric IP ordering if helpful.

## Names and records

- All names are lowercase, absolute, and end with a dot.
- A name exists in the zone if it has at least one supplied record of any type.
- An A RRset is a set of A records at the same owner name; an AAAA RRset is the equivalent for AAAA records. Each RRset has one shared TTL.
- A CNAME record has a single target: a lowercase absolute name.

## Resolving a query

Process the queries in their given order and resolve each one independently.

1. Start at the queried name.
2. If that name has an RRset of the requested type (A for an A query, AAAA for an AAAA query), the outcome is **ANSWER**. Use that RRset as the terminal records and as the final trace step. Do not follow any CNAME at that name.
3. Otherwise, if the name has a CNAME, add a trace step for that CNAME with its single target, then continue from step 2 at the target name.
4. Otherwise, if the name exists in the zone, the outcome is **NODATA**.
5. Otherwise, the outcome is **NXDOMAIN**.

## CNAME loops

While following CNAMEs, track every owner name visited in this query's chain. If you reach a name that was already visited, stop and report **CNAME_LOOP**. The repeated name is the canonical name for that outcome.

## Output rules

- Produce exactly one resolution per query, in the same order as the queries, copying the original queried name and queried type.
- For **ANSWER**, sort the terminal address records by numeric IP address value: IPv4 as a 32-bit integer, IPv6 as a 128-bit integer. Use that same sorted RRset as the final trace step.
- For **NXDOMAIN**, **NODATA**, and **CNAME_LOOP**, the returned address records are empty, but any CNAME trace steps that were followed before the outcome are kept.
- Each CNAME trace step keeps its single target; no sorting applies to it.
- The TTL used for each trace step is the shared TTL of the RRset that produced it.
- The canonical name for a result is the final name examined: the terminal name for ANSWER, the existing name for NODATA, the missing name for NXDOMAIN, and the repeated name for CNAME_LOOP.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "resolutions": [
    {
      "query_name": "<query name copied exactly from the task>",
      "query_type": "<one of A, AAAA>",
      "status": "<one of ANSWER, NXDOMAIN, NODATA, CNAME_LOOP>",
      "canonical_name": "<final name examined, including a repeated name when a CNAME loop is detected>",
      "answers": [
        {
          "name": "<lowercase absolute owner name ending in a dot>",
          "record_type": "<one of A, AAAA, CNAME>",
          "value": "<iP address or lowercase absolute CNAME target>",
          "ttl": <a whole number: non-negative time-to-live in seconds>
        }
      ],
      "steps": [
        {
          "name": "<owner name examined during resolution>",
          "record_type": "<one of A, AAAA, CNAME>",
          "values": [
            "<string>"
          ],
          "ttl": <a whole number: shared TTL for the selected RRset>
        }
      ]
    }
  ]
}
```

Its fields:

- `resolutions` (list): Exactly one deterministic result for every query in input order
  - `query_name` (text): Query name copied exactly from the task
  - `query_type` (one of `A`, `AAAA`): Query type copied exactly from the task
  - `status` (one of `ANSWER`, `NXDOMAIN`, `NODATA`, `CNAME_LOOP`): Deterministic resolution outcome
  - `canonical_name` (text): Final name examined, including a repeated name when a CNAME loop is detected
  - `answers` (list): Canonical ordered terminal A or AAAA records; empty unless status is ANSWER
    - `name` (text): Lowercase absolute owner name ending in a dot
    - `record_type` (one of `A`, `AAAA`, `CNAME`): DNS record type
    - `value` (text): IP address or lowercase absolute CNAME target
    - `ttl` (whole number): Non-negative time-to-live in seconds
  - `steps` (list): CNAME RRsets followed and the terminal address RRset when present
    - `name` (text): Owner name examined during resolution
    - `record_type` (one of `A`, `AAAA`, `CNAME`): Record type followed or returned
    - `values` (list): Canonical ordered values in the selected RRset
    - `ttl` (whole number): Shared TTL for the selected RRset
