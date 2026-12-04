---
name: find-root-cause
description: Find the service whose failure explains an outage's alerts, from the services' dependencies and alert times, with its blast radius and the other candidate roots.
---

# Find the root cause of an outage

The input is a set of services: for each one, the services it calls directly (its dependencies) and, if it is alerting, when its alert fired (UTC). A service with no alert time is not alerting.

## Steps

1. Follow dependencies transitively: a service depends on everything it calls, everything those call, and so on, through alerting and non-alerting services alike.
2. A **candidate root** is an alerting service none of whose transitive dependencies is alerting.
3. A candidate's **blast radius** is the number of alerting services that transitively depend on it (through any chain, including non-alerting services in between). The candidate itself is not counted.
4. The **root cause** is the candidate with the largest blast radius. On a tie, the one whose alert fired earlier; if still tied, the alphabetically first name.
5. The **other candidates** are every other candidate root, sorted alphabetically.

The earliest alert is not always the root cause: a noisy service can alert first without explaining anything.

## Result

End the reply with exactly these lines:

```
Root cause: <service>
Blast radius: <number>
Other candidates: <names, comma-separated, alphabetical; or none>
```
