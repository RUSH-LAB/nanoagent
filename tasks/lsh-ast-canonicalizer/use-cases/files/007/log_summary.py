#!/usr/bin/env python3
"""Summarize an nginx access log: busiest clients, slowest paths, error rate per hour.

Expects the default "combined" format with $request_time appended at the end.
"""

import gzip
import re
import sys
from collections import Counter, defaultdict

LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<when>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\d+|-) "[^"]*" "(?P<agent>[^"]*)" (?P<took>[\d.]+)'
)
BOTS = ("bot", "crawler", "spider", "curl")
ignored = 0


def read_lines(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as log:
        for line in log:
            yield line.rstrip("\n")


def parse(lines):
    global ignored
    hits = [m.groupdict() for line in lines if (m := LINE.match(line))]
    ignored += sum(1 for line in lines if not LINE.match(line))
    return [hit for hit in hits if not any(bot in hit["agent"].lower() for bot in BOTS)]


def top_clients(hits, n=5):
    counts = Counter(hit["ip"] for hit in hits)
    return [(ip, count) for ip, count in counts.most_common(n)]


def slowest_paths(hits, n=5):
    times = defaultdict(list)
    for hit in hits:
        path = hit["path"].split("?")[0]
        times[path].append(float(hit["took"]))
    averages = {path: sum(took) / len(took) for path, took in times.items() if len(took) >= 3}
    return sorted(averages.items(), key=lambda item: item[1], reverse=True)[:n]


def error_rate_by_hour(hits):
    by_hour = defaultdict(lambda: [0, 0])
    for hit in hits:
        hour = hit["when"].split(":")[1]
        by_hour[hour][0] += 1
        by_hour[hour][1] += hit["status"].startswith("5")
    return {hour: errors / total for hour, (total, errors) in sorted(by_hour.items()) if total}


def busiest_hour(rates, hits):
    totals = Counter(hit["when"].split(":")[1] for hit in hits)
    if not totals:
        return None
    peak = max(totals.values())
    return min(hour for hour, count in totals.items() if count == peak and (rate := rates.get(hour)) is not None and rate < 1)


def report(path):
    lines = list(read_lines(path))
    hits = parse(lines)
    print(f"{len(hits)} requests from {len({hit['ip'] for hit in hits})} clients ({ignored} lines skipped)")
    for ip, count in top_clients(hits):
        print(f"  {ip:<16}{count:>7}")
    for path, took in slowest_paths(hits):
        print(f"  {took:6.3f}s  {path}")
    rates = error_rate_by_hour(hits)
    print("  ".join(f"{hour}h {rate:.1%}" for hour, rate in rates.items()))
    print(f"busiest hour: {busiest_hour(rates, hits)}")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["/var/log/nginx/access.log"]:
        report(name)
