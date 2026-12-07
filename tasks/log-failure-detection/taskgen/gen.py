"""Writes log-failure-detection's cases (jobs.txt, scheduler.log, use case, verifier) and checks that every plausible
misreading changes some case's answer. Cases 001-003 are the student's batches (src/plugin/datasets.py) with real
job names; 004-005 are new. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/log-failure-detection")
sys.path.insert(0, "submissions/log-failure-detection/src")
sys.path.insert(0, str(TASK / "verifiers"))
from jobs import FAIL, KINDS, answer, read  # noqa: E402
from plugin.datasets import FIXTURES  # noqa: E402


def student(batch, names):
    fixture = FIXTURES[batch]
    return ([names[j] for j in fixture["jobs"]],
            [(e["timestamp"], e["sequence"], names[e["job_id"]], e["event"]) for e in fixture["events"]])


def own(day, jobs, rows):
    """rows: (HH:MM:SS, seq, job, event) in the order the merged log lists them."""
    return jobs, [(f"{day}T{clock}Z", seq, job, event) for clock, seq, job, event in rows]


CASES = {
    "001": student("retries", {"A": "etl-orders", "B": "etl-customers", "C": "rebuild-search-index", "D": "export-finance",
                               "E": "nightly-backup", "F": "purge-temp-files"}),
    "002": student("edge", {"Q": "send-digest-emails", "T": "sync-inventory", "S": "refresh-dashboards",
                            "M": "rotate-logs"}),
    "003": student("all-good", {"Z": "db-vacuum", "Y": "cert-renewal-check"}),
    # a retried job whose SUCCESS is logged before its earlier ERROR by another worker; a job only queued; one
    # whose START is the last line although it finished
    "004": own("2026-11-03", ["import-bank-feeds", "reconcile-payments", "generate-invoices", "archive-reports",
                              "notify-overdue"], [
        ("01:00:00", 1, "import-bank-feeds", "QUEUED"), ("01:00:05", 2, "import-bank-feeds", "START"),
        ("01:20:00", 6, "import-bank-feeds", "SUCCESS"), ("01:04:10", 3, "import-bank-feeds", "ERROR"),
        ("01:05:00", 4, "reconcile-payments", "QUEUED"), ("01:05:00", 5, "import-bank-feeds", "START"),
        ("01:30:00", 9, "generate-invoices", "SUCCESS"), ("01:21:00", 7, "archive-reports", "QUEUED"),
        ("01:22:00", 8, "generate-invoices", "START")]),
    # two events of one job in the same second, told apart by seq; a job still running; a job that never ran
    "005": own("2026-11-04", ["train-recommender", "score-churn", "refresh-features", "publish-model"], [
        ("03:00:00", 1, "refresh-features", "START"), ("03:10:00", 2, "refresh-features", "SUCCESS"),
        ("03:10:00", 3, "train-recommender", "START"),
        ("03:42:17", 4, "train-recommender", "ERROR"), ("03:42:17", 7, "train-recommender", "ERROR"),
        ("03:15:00", 6, "score-churn", "START"), ("03:42:17", 5, "train-recommender", "SUCCESS")]),
}
NOTES = {"001": "worker-2 heartbeat", "004": "worker-1 lost connection to queue, reconnecting",
         "005": "worker-3 heartbeat"}
PROMPTS = {
    "001": "Morning. Can you tell me which of last night's jobs need attention? The jobs we expect are in jobs.txt and "
           "the scheduler's log is scheduler.log.",
    "002": "Something's off with the overnight run. jobs.txt has what should have run, scheduler.log is the merged log "
           "from the workers. What's the status of each job?",
    "003": "Sanity check on the maintenance jobs (jobs.txt, scheduler.log): did everything finish?",
    "004": "finance batch from last night, which jobs failed or didn't run? jobs.txt and scheduler.log attached. the "
           "log is merged from two workers so lines aren't in order",
    "005": "The ML pipeline alerted at 3:42. Can you go through scheduler.log and tell me where each job in jobs.txt "
           "ended up, and what needs someone to look at it?",
}
VERIFIER = '''"""Use case {case} of log-failure-detection: each job's final status from its jobs.txt and scheduler.log."""

from jobs import answer, check_answer

EXPECTED = answer("{case}")


def check(run):
    return check_answer(run, EXPECTED)
'''


def misread(case, name):
    jobs, events = read(case)
    order = {"list order": lambda e: events.index(e), "timestamp only": lambda e: e.timestamp}
    final = {}
    for job in jobs:
        mine = [e for e in events if e.job_id == job]
        if not mine:
            final[job] = "missing"
            continue
        key = order.get(name, lambda e: (e.timestamp, e.sequence))
        last = max(mine, key=key) if name != "timestamp only" else sorted(mine, key=key)[-1]
        final[job] = KINDS[last.event]
    fail = {"queued counted": FAIL | {"queued"}, "running not counted": FAIL - {"running"},
            "missing not counted": FAIL - {"missing"}}.get(name, FAIL)
    attention = [job for job in jobs if final[job] in fail]
    return [f"{job}: {final[job]}" for job in jobs] + [f"Needs attention: {', '.join(attention) or 'none'}"]


MISTAKES = ["list order", "timestamp only", "queued counted", "running not counted", "missing not counted"]
caught = {m: [] for m in MISTAKES}
for case, (jobs, events) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "jobs.txt").write_text("".join(f"{job}\n" for job in jobs), encoding="utf-8")
    lines = [f"{stamp} seq={seq} job={job} {event}" for stamp, seq, job, event in events]
    if case in NOTES:
        lines.insert(len(lines) // 2, f"{events[len(events) // 2][0]} {NOTES[case]}")
    (folder / "scheduler.log").write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"jobs.txt": f"use-cases/files/{case}/jobs.txt",
                      "scheduler.log": f"use-cases/files/{case}/scheduler.log"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case), encoding="utf-8")
    right = answer(case)
    print(case, right)
    for m in MISTAKES:
        if misread(case, m) != right:
            caught[m].append(case)
print(caught)
