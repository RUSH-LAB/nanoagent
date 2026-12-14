---
name: compute-sla-credits
description: Compute exact monthly cloud SLA downtime, uptime percentages, and service credits from contract tiers and an incident export.
---

# Compute monthly SLA service credits

Given a billing month in UTC, a `contracts.json` file, and an `incidents.csv` export, calculate the qualifying downtime, uptime percentage, credit tier, and USD credit owed for each contracted service.

## Inputs

- `contracts.json` maps each contracted service name under `services` to:
  - `monthly_fee_usd`: the base monthly fee in USD (exact decimal string),
  - `excluded_causes`: a list of incident `cause` strings excluded from SLA credits,
  - `tiers`: a list of objects with `below_uptime_pct` (exact decimal string) and `credit_pct` (integer percentage).
- `incidents.csv` has columns `incident_id`, `service`, `start_utc`, `end_utc`, `cause`, and `planned_maintenance`. Timestamps are UTC ISO-8601 strings (`YYYY-MM-DDTHH:MM:SSZ`).

## Qualifying downtime

1. Define the billing month as the half-open UTC interval `[month_start, month_end)` from `00:00:00Z` on the first day of that month to `00:00:00Z` on the first day of the following month. Respect exact calendar month lengths, including 29-day leap-year Februaries.
2. Ignore an incident row if:
   - its `service` is not listed in `contracts.json`,
   - `planned_maintenance` is `true` (case-insensitive),
   - its `cause` appears in that service's `excluded_causes`, or
   - `end_utc <= start_utc`.
3. Clip every remaining incident interval `[start_utc, end_utc)` to `[month_start, month_end)`. Ignore rows whose clipped interval is empty.
4. For each service, merge all overlapping or adjacent clipped intervals into disjoint intervals before summing their durations. Overlapping incident alerts for the same service must never be double-counted. Let `downtime_seconds` be the exact integer sum of merged outage seconds.

## Uptime, credit tier, and rounding

Use exact integer or `Decimal` / rational arithmetic throughout; never rely on binary floating-point comparisons.

1. Let `month_seconds` be the exact total seconds in the billing month. Exact uptime percentage is `((month_seconds - downtime_seconds) * 100) / month_seconds`.
2. A tier matches if and only if exact uptime percentage is **strictly less than** `below_uptime_pct` (exact equality does not trigger the tier). Among all matching tiers, choose the one with the largest `credit_pct`, or `0` if none matches.
3. Credit owed for a service is `monthly_fee_usd * credit_pct / 100`, rounded to 2 decimal places using half-up rounding (`ROUND_HALF_UP`: `.xx5` rounds away from zero).
4. Display each service's uptime percentage rounded to 4 decimal places using `ROUND_HALF_UP`.
5. `Total credit` is the exact sum of the rounded per-service USD credits.

## Output format

Explain briefly any skipped or merged incidents, then end your reply with `<answer>` on a line of its own, one line per service from `contracts.json` in alphabetical order of service name, a `Total credit:` summary line, and `</answer>` on a line of its own:

```
<answer>
api-gateway: 1800s, 99.9306%, 10%, $1200.00
auth-service: 0s, 100.0000%, 0%, $0.00
Total credit: $1200.00
</answer>
```
