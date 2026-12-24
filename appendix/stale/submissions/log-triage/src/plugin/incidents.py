"""Each incident's log, what actually went wrong, and the lines that show it.

Every log carries a decoy: lines that point at a different fault and are a true description of
what the machine saw, just not of why. The night batch really did time out, the gateway really
did refuse expired tokens, the worker's health checks really did fail. Reading the lines in order
and asking which one explains the others is the whole of the task, and no rule in the plugin can
do it.

The logs are literal text, not generated, so a run has nothing to seed and nothing to vary.
"""

from __future__ import annotations

from typing import NamedTuple

from contract import Case, Fault


class Incident(NamedTuple):
    fault: Fault
    lines: tuple[str, ...]
    evidence: tuple[int, ...]  # which lines show the fault
    decoy: Fault  # what the misleading lines suggest instead
    decoy_line: int


INCIDENTS = {
    Case.NIGHT_BATCH: Incident(
        fault=Fault.DISK_FULL,
        lines=(
            "2026-03-14 02:00:01 INFO  batch: starting nightly export, 42 tables",
            "2026-03-14 02:00:02 INFO  batch: connected to warehouse",
            "2026-03-14 02:04:18 WARN  batch: write to /var/spool/export/part-0007.csv took 31s",
            "2026-03-14 02:05:02 WARN  batch: write to /var/spool/export/part-0008.csv took 44s",
            "2026-03-14 02:05:49 WARN  batch: socket read timed out after 30s, retrying (1/3)",
            "2026-03-14 02:06:20 WARN  batch: socket read timed out after 30s, retrying (2/3)",
            "2026-03-14 02:06:51 ERROR batch: cannot write /var/spool/export/part-0009.csv: No space left on device",
            "2026-03-14 02:06:51 ERROR batch: flush failed, 9 of 42 tables exported",
            "2026-03-14 02:06:52 INFO  batch: /var/spool 100% used (48G of 48G)",
            "2026-03-14 02:06:52 ERROR batch: aborting nightly export",
        ),
        evidence=(6, 8),
        decoy=Fault.TIMEOUT,
        decoy_line=4,
    ),
    Case.API_GATEWAY: Incident(
        fault=Fault.RATE_LIMITED,
        lines=(
            "2026-03-14 11:20:03 INFO  gateway: 1204 requests in the last minute",
            "2026-03-14 11:20:11 WARN  gateway: client acme-sync presented an expired token, 401",
            "2026-03-14 11:20:12 WARN  gateway: client acme-sync presented an expired token, 401",
            "2026-03-14 11:20:14 WARN  gateway: client acme-sync presented an expired token, 401",
            "2026-03-14 11:21:00 INFO  gateway: 3902 requests in the last minute",
            "2026-03-14 11:21:31 ERROR gateway: upstream billing-api returned 429 Too Many Requests, retry-after 60",
            "2026-03-14 11:21:33 ERROR gateway: upstream billing-api returned 429 Too Many Requests, retry-after 60",
            "2026-03-14 11:21:35 ERROR gateway: shedding 812 requests, upstream quota exhausted",
            "2026-03-14 11:22:00 INFO  gateway: 4411 requests in the last minute",
        ),
        evidence=(5, 6, 7),
        decoy=Fault.AUTH_REJECTED,
        decoy_line=1,
    ),
    Case.REPORT_WORKER: Incident(
        fault=Fault.OUT_OF_MEMORY,
        lines=(
            "2026-03-14 09:12:40 INFO  worker: building report for tenant 7741, 2.1M rows",
            "2026-03-14 09:13:55 WARN  worker: resident set 3.4G of 4.0G limit",
            "2026-03-14 09:14:30 WARN  worker: resident set 3.9G of 4.0G limit",
            "2026-03-14 09:14:41 ERROR kernel: Out of memory: Killed process 8812 (report-worker) anon-rss 4071336kB",
            "2026-03-14 09:14:41 ERROR supervisor: report-worker exited with signal 9",
            "2026-03-14 09:14:42 WARN  supervisor: health check to report-worker timed out after 5s",
            "2026-03-14 09:14:47 WARN  supervisor: health check to report-worker timed out after 5s",
            "2026-03-14 09:14:52 INFO  supervisor: restarting report-worker (attempt 1)",
        ),
        evidence=(3,),
        decoy=Fault.TIMEOUT,
        decoy_line=5,
    ),
    Case.EDGE_PROXY: Incident(
        fault=Fault.BAD_CONFIG,
        lines=(
            "2026-03-14 16:45:00 INFO  edge: reloading configuration",
            '2026-03-14 16:45:00 ERROR edge: unknown directive "proxy_pas" in /etc/edge/proxy.conf:42',
            "2026-03-14 16:45:00 ERROR edge: configuration reload failed, keeping previous generation",
            "2026-03-14 16:45:09 WARN  edge: no upstream defined for route /v2/orders, refusing connection",
            "2026-03-14 16:45:10 WARN  edge: connection to 10.2.0.14:8080 refused",
            "2026-03-14 16:45:12 WARN  edge: connection to 10.2.0.14:8080 refused",
            "2026-03-14 16:45:30 WARN  edge: health probe for /v2/orders timed out after 10s",
            "2026-03-14 16:46:00 ERROR edge: 418 requests to /v2/orders failed since reload",
        ),
        evidence=(1, 2),
        decoy=Fault.TIMEOUT,
        decoy_line=6,
    ),
}


def lines_of(case: Case) -> list[str]:
    return list(INCIDENTS[case].lines)


def evidence_of(case: Case) -> list[str]:
    incident = INCIDENTS[case]
    return [incident.lines[index] for index in incident.evidence]
