"""Writes triage-root-cause's five cases: the student's seeded outages (outage.outage) as the service catalog's
dependency export and the alerting system's export (a second alert on some failing services), the on-call engineer's
question in words, verifiers on the student's checks.root_cause, and checks every plausible mistake changes some case:
python3 gen.py <repo>"""

import csv
import json
import random
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/triage-root-cause"
sys.path[:0] = [str(REPO / "submissions/triage-root-cause/src"), str(REPO / "submissions/triage-root-cause")]
from plugin.outage import outage  # noqa: E402

sys.path.insert(0, str(TASK / "verifiers"))
import outage as reading  # noqa: E402

CASES = {
    "001": (4, 14, "We're mid-outage and half the dashboards are red. I've attached the service dependencies from the "
                   "catalog and the alert export. Which service actually broke? How many of the alerting services did "
                   "it take down with it, and does anything else look like a separate problem?"),
    "002": (2, 20, "Lots of alerts firing at once. Dependency export and the alerts so far are attached. What's the root "
                   "cause, how many alerting services is it responsible for, and are there any independent failures?"),
    "003": (9, 20, "can you find the root cause for me? alerts and the service dependency list are attached. also how "
                   "many alerting services it took down and whether anything else is failing on its own"),
    "004": (5, 20, "Writing the postmortem for this afternoon's incident. From the attached alert export and the "
                   "dependency map, which service was the root cause, how many alerting services failed because of it, "
                   "and which alerts were independent of it?"),
    "005": (11, 20, "The pager went off for a bunch of services. I've attached what fired plus our dependency export. "
                    "Where do I start, how much did it take down, and is there anything I should look at separately?"),
}
CASCADE = {"002": "email-svc", "004": "ads-api"}  # an independent failure whose caller pages too
KINDS = ["HighErrorRate", "HighLatency", "HealthCheckFailing"]
STAMP = "%Y-%m-%dT%H:%M:%SZ"

VERIFIER = '''"""Use case {n} of triage-root-cause: the student's outage for seed {seed}, {services} services."""

from outage import check_root, root_lines

EXPECTED = root_lines("{n}")


def check(run):
    return check_root(run, EXPECTED)
'''


def reach(start, edges):
    seen, stack = set(), [start]
    while stack:
        for nxt in edges[stack.pop()]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def misread(services, *, earliest=False, count_self=False, all_dependents=False, direct_only=False,
            others_all_outside=False):
    alerting = {n for n, e in services.items() if e["alert"]}
    edges = {n: set(e["depends_on"]) for n, e in services.items()}
    callers = {n: {c for c in services if n in edges[c]} for n in services}
    up = {n: (callers[n] if direct_only else reach(n, callers)) for n in services}
    cands = {n: len(up[n] if all_dependents else up[n] & alerting) + count_self
             for n in alerting if not reach(n, edges) & alerting}
    root = (min(alerting, key=lambda n: (services[n]["alert"], n)) if earliest
            else min(cands, key=lambda n: (-cands[n], services[n]["alert"], n)))
    blast = len((up[root] if all_dependents else up[root] & alerting)) + count_self
    others = sorted(alerting - {root} - reach(root, callers)) if others_all_outside else sorted(set(cands) - {root})
    return [f"Root cause: {root}", f"Took down: {blast}", f"Other sources: {', '.join(others) or 'none'}"]


MISTAKES = {"the earliest alert blamed": {"earliest": True}, "the root counted in what it took down": {"count_self": True},
            "every dependent counted, alerting or not": {"all_dependents": True},
            "only direct dependents counted": {"direct_only": True},
            "every alert outside the blast radius called independent": {"others_all_outside": True}}
data = {}
for folder in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(folder)
for n, (seed, size, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    services = outage(seed, size)["services"]
    # Real outages are messier than the student's: a frontend above the root that retries and never alerts, and in
    # some cases a caller of an independent failure that pages too.
    edges = {name: set(entry["depends_on"]) for name, entry in services.items()}
    callers = {name: {c for c in services if name in edges[c]} for name in services}
    root = misread(services)[0].removeprefix("Root cause: ")
    quiet = sorted(name for name in reach(root, callers) if not callers[name])
    services[quiet[0]]["alert"] = None
    if n in CASCADE:
        source = CASCADE[n]
        caller = sorted(c for c in callers[source] if not services[c]["alert"])[0]
        when = datetime.strptime(services[source]["alert"], STAMP) + timedelta(seconds=75)
        services[caller]["alert"] = when.strftime(STAMP)
    data[n] = services
    with open(folder / "dependencies.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["service", "depends_on"])
        writer.writerows([name, target] for name in sorted(services) for target in services[name]["depends_on"])
    rng = random.Random(seed)
    alerts = []
    for name, entry in services.items():
        if entry["alert"]:
            first = datetime.strptime(entry["alert"], STAMP)
            kinds = rng.sample(KINDS, rng.choice([1, 1, 2]))
            alerts.append((first, name, kinds[0]))
            if len(kinds) == 2:
                alerts.append((first + timedelta(seconds=rng.randint(30, 400)), name, kinds[1]))
    with open(folder / "alerts.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["fired_at", "service", "alert", "severity"])
        writer.writerows([moment.strftime(STAMP), name, kind, "critical" if kind != "HighLatency" else "warning"]
                         for moment, name, kind in sorted(alerts))
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, seed=seed, services=size), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
           "files": {name: f"use-cases/files/{n}/{name}" for name in ("dependencies.csv", "alerts.csv")}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = reading.root_lines(n)
    assert expected == misread(services), (n, expected, misread(services))
    print(n, expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n in CASES if misread(data[n], **kw) != misread(data[n])]
    print(f"{mistake:56} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
