"""Checks that each plausible mistake changes at least one case's sessions.

    cd tasks/sz-event-session-groups/verifiers && python3 ../taskgen/mutants.py
"""

import csv
import importlib
import sys

sys.path.insert(0, ".")
import sessions  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def grouped(events, gap, key, joins):
    rows = []
    for event_id, user, minute in sorted(events, key=key):
        if rows and rows[-1]["user"] == user and joins(rows[-1], minute, gap):
            rows[-1]["end"] = minute
            rows[-1]["event_ids"].append(event_id)
        else:
            rows.append({"user": user, "start": minute, "end": minute, "event_ids": [event_id]})
    return rows, len(rows)


BY_USER = lambda r: (r[1], r[2], r[0])  # noqa: E731
MUTANTS = {
    "a gap equal to the limit splits": lambda e, g: grouped(e, g, BY_USER, lambda s, m, g: m - s["end"] < g),
    "the gap measured from the session's start": lambda e, g: grouped(e, g, BY_USER, lambda s, m, g: m - s["start"] <= g),
    "events taken in file order": lambda e, g: grouped(e, g, lambda r: 0, lambda s, m, g: abs(m - s["end"]) <= g),
    "users interleaved by time": lambda e, g: grouped(e, g, lambda r: (r[2], r[0]), lambda s, m, g: m - s["end"] <= g),
}


def clock_only(n):
    """The events with only their time of day, so a session over midnight wraps."""
    with (sessions.FILES / n / "events.csv").open(encoding="utf-8", newline="") as handle:
        return [(r["event_id"], r["user_id"], int(r["event_time"][11:13]) * 60 + int(r["event_time"][14:16]))
                for r in csv.DictReader(handle)]

MUTANTS["time of day only, so midnight wraps"] = None
failed = False
for name, mutant in MUTANTS.items():
    wrong = []
    for n in CASES:
        rows, _ = mutant(sessions.events(n), V[n].GAP) if mutant else sessions.solve(clock_only(n), V[n].GAP)
        got = [f"{row['user']}: {', '.join(row['event_ids'])}" for row in rows]
        if sessions.sessions(got) != sessions.sessions(V[n].EXPECTED):
            wrong.append(n)
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
