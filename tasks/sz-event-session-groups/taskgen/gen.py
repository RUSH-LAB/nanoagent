"""Writes sz-event-session-groups: each case's analytics events export (unordered, several users interleaved, at
minute resolution), its verifier, the use case and env.

    python3 gen.py <repo root>
"""

import csv
import json
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

T = Path(sys.argv[1]) / "tasks/sz-event-session-groups"
NAMES = ["app_open", "screen_view", "search", "add_to_cart", "screen_view", "checkout", "screen_view", "share"]

# Each case: (doc, gap in minutes, when it starts, per user the minute offsets of their events, the message). Offsets
# put gaps exactly at the limit, one past it, ties within a minute, and runs whose span exceeds the gap.
CASES = {
    "001": ("a 30-minute inactivity rule over one morning", 30, "2025-03-04 08:00",
            {"u_1842": [0, 12, 12, 42, 73, 110, 118], "u_2077": [5, 40, 70, 71, 140], "u_3310": [20, 50, 51, 81, 200]},
            "Our mobile analytics export from Tuesday morning is attached. Can you group each user's events into sessions? A session ends after 30 minutes with no activity."),
    "002": ("a 15-minute rule", 15, "2025-06-11 13:30",
            {"u_501": [0, 15, 31, 45, 60, 61], "u_777": [3, 3, 19, 34, 90, 104], "u_909": [8, 23, 24, 40, 41, 56]},
            "We define a session as activity with gaps of 15 minutes or less. How do these users' events split into sessions? Export from the analytics dashboard attached."),
    "003": ("an hour's rule across midnight", 60, "2025-09-19 22:10",
            {"web-48": [0, 55, 115, 116, 177, 240], "web-52": [10, 70, 131, 190, 250, 251], "web-60": [30, 90, 91, 150]},
            "Friday night's site events are attached, some people were still browsing after midnight. With an hour of inactivity ending a session, what sessions does each visitor have?"),
    "004": ("a 45-minute rule with many ties", 45, "2025-11-02 09:00",
            {"c-12": [0, 0, 0, 45, 90, 136, 181], "c-19": [10, 54, 55, 100, 145, 146, 192], "c-27": [44, 89, 89, 134]},
            "Can you sessionize this events export for me? Our rule is a 45 minute timeout between events. I need which events fall in each session, per customer."),
    "005": ("a 20-minute rule over a longer stretch", 20, "2025-12-15 10:00",
            {"a91": [0, 20, 40, 60, 80, 101], "b07": [2, 22, 23, 44, 64, 85, 105], "k33": [15, 35, 36, 57, 300, 320]},
            "quick sessionization question: 20 min inactivity timeout, events export attached. what are the sessions for each user?"),
}


for n, (doc, gap, start, users, prompt) in CASES.items():
    rng = random.Random(f"sessions-{n}")
    base = datetime.strptime(start, "%Y-%m-%d %H:%M")
    rows = [(user, minute) for user, minutes in users.items() for minute in minutes]
    rng.shuffle(rows)
    ids = rng.sample(range(100000, 999999), len(rows))
    folder = T / f"use-cases/files/{n}"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "events.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["event_id", "user_id", "event_time", "event_name"])
        for (user, minute), number in zip(rows, ids):
            out.writerow([f"ev{number}", user, (base + timedelta(minutes=minute)).strftime("%Y-%m-%d %H:%M"),
                          rng.choice(NAMES)])
    (T / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"events.csv": f"use-cases/files/{n}/events.csv"}},
        indent=2) + "\n")
    (T / f"verifiers/verifier_{n}.py").write_text(
        f'"""Use case {n} of sz-event-session-groups: {doc}."""\n\n'
        "from sessions import check_sessions, expected\n\n"
        "# What the message says: the inactivity gap, in minutes, that ends a session.\n"
        f"GAP = {gap}\n"
        f'EXPECTED = expected("{n}", GAP)\n\n\n'
        f'def check(run):\n    return check_sessions(run, EXPECTED)\n')
(T / "env").mkdir(exist_ok=True)
(T / "env/.python-version").write_text("3.13.17\n")
(T / "env/pyproject.toml").write_text(
    '[project]\nname = "sz-event-session-groups"\nversion = "0.1.0"\n'
    'description = "The Python environment of every run of the sz-event-session-groups task."\n'
    'requires-python = ">=3.13"\ndependencies = []\n')
