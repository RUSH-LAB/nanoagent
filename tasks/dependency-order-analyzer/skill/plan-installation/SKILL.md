---
name: plan-installation
description: Work out the order to bring up the services of a Docker Compose file from their depends_on, or find the dependency cycle that blocks it.
---

# Plan the start order of a Compose project

The person gives a Docker Compose file. Every service under `services:` must be started after every service it depends on.

## Reading dependencies

Resolve YAML aliases and merge keys before reading `depends_on`. If a service defines its own `depends_on`, that value replaces the inherited one in full.

A service's dependencies are the services named under its `depends_on`, in either form Compose allows:

- the short form, a list: `depends_on: [db, redis]`;
- the long form, a mapping from each service to its options (`condition: service_healthy`, `service_started`, `service_completed_successfully`, `required: false` and so on). Every service named there is a dependency, whatever its condition, and even when `required: false`.

Nothing else in the file (`links`, `environment`, networks, volumes) makes a dependency. Service names are copied exactly as the file writes them.

## Ordering

Build the order one service at a time. A service is ready once every service it depends on is already in the order. Each time, take the ready service whose name comes first in plain character order, add it, and repeat until every service is in. The order lists every service exactly once.

If at some point services are left but none is ready, the dependencies contain a cycle and no order exists. Then find one cycle: services that each depend on the next, the last depending on the first. Report only the services on the cycle itself, not ones merely waiting behind it.

## Output format

End your reply with `<answer>`, then one line, then `</answer>`, each on a line of its own.

If an order exists, the line is `Start order: ` and every service in that order, separated by `, `.

If there is a cycle, the line is `Cycle: ` and the services of one cycle, each depending on the one after it, starting from any of them and repeating that first service at the end, separated by `, `, as in `Cycle: alpha, beta, gamma, alpha` when alpha depends on beta, beta on gamma and gamma on alpha.
