---
name: outage-root-cause
description: Find the service whose failure explains an outage's alerts from the dependency and alert exports, how many alerting services it took down, and which failures are independent.
---

# Find an outage's root cause

An on-call engineer attaches the service dependencies from the catalog and the alerts that have fired, and asks which service actually broke, how many of the alerting services it took down, and whether anything else is failing on its own.

## The exports

- **Dependencies**: CSV `service,depends_on`, one row per dependency: `service` calls `depends_on`. A service that depends on nothing appears only in the second column.
- **Alerts**: CSV `fired_at,service,alert,severity`, one row per alert, times in UTC. A service may fire more than one alert: it is **alerting**, and its alert time is its first.

## The rule

A failure travels up the dependencies: when a service breaks, the services that depend on it, directly or through others, fail too.

1. **Candidates.** An alerting service is a candidate root when nothing it depends on, directly or transitively, is alerting. A service with an alerting dependency is explained by that dependency, however early it alerted.
2. **What it took down.** A candidate's count is the number of **alerting** services that depend on it, directly or transitively. Services that depend on it but never alerted don't count, and neither does the candidate itself.
3. **Root cause.** The candidate with the largest count; on a tie, the one that alerted first, then the name. The earliest alert is often not the root cause.
4. **Other sources.** Every other candidate is an independent failure. An alerting service that depends on one of them is explained by it, not a source of its own.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then three lines: `Root cause: ` and the service; `Took down: ` and its count; `Other sources: ` and the other candidates separated by `, ` in any order, or `none`; then `</answer>` on a line of its own.
