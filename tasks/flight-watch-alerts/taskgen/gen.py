"""Writes flight-watch-alerts' five cases: the student's fare histories as a price tracker's CSV export, the
verifiers, and checks that every plausible misreading of the alert rule changes some case:
python3 gen.py <repo>"""

import csv
import json
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(sys.argv[1])
SUB = REPO / "submissions/flight-watch-alerts"
TASK = REPO / "tasks/flight-watch-alerts"
sys.path.insert(0, str(TASK / "verifiers"))
import watch  # noqa: E402

HISTORY = json.loads((SUB / "src/plugin/data/fare_history.json").read_text(encoding="utf-8"))
AIRLINE = {"IAH-JFK-DEC": "United", "HOU-LAX-NOV": "Southwest", "AUS-SEA-FEB": "Alaska", "IAH-ORD-JAN": "United",
           "DFW-BOS-LEAP": "American"}
NAME = "fare_history.csv"

# Each case: the student's watch, the target the person set, the prompt.
CASES = {
    "001": ("IAH-JFK-DEC", 250,
            "I set a fare alert at $250 for Houston to New York in December and the tracker's history is attached. "
            "Which of these price checks should have sent me an alert?"),
    "002": ("HOU-LAX-NOV", 200,
            "My Hobby to LAX watch has a $200 target. I think it pinged me too many times, can you tell me which "
            "checks in the export were supposed to alert?"),
    "003": ("AUS-SEA-FEB", 300,
            "hey, the price on my Austin to Seattle watch keeps bouncing around $300, which is my target. here's the "
            "history from the tracker, which checks alert?"),
    "004": ("IAH-ORD-JAN", 180,
            "I'm watching Houston to Chicago for January with a target of $180. Attached is everything the tracker "
            "logged so far. Did any of these checks trigger an alert, and if so which ones?"),
    "005": ("DFW-BOS-LEAP", 205,
            "Dallas to Boston around the end of February, target price $205. The price check log is attached. Which "
            "checks would have sent alerts?"),
}

VERIFIER = '''"""Use case {n} of flight-watch-alerts: the student's fare watch {watch_id}."""

from watch import alert_times, check_alerts

TARGET = {target}  # the target price the person says they set, in dollars
EXPECTED = alert_times("{n}", "{name}", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
'''

for n, (watch_id, target, prompt) in CASES.items():
    w = HISTORY[watch_id]
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / NAME, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Checked at", "Route", "Airline", "Lowest fare (USD)"])
        for c in w["checks"]:
            writer.writerow([c["at"].replace("T", " "), f"{w['origin']}-{w['destination']}", AIRLINE[watch_id], c["price"]])
    (TASK / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, watch_id=watch_id, target=target, name=NAME), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {NAME: f"use-cases/files/{n}/{NAME}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")


def schedule(checks, target, *, drop=2, wait=720, strict_drop=False, strict_wait=False, no_reset=False,
             vs_previous=False, strict_target=False):
    """The alert rule, written again with one reading changed at a time."""
    out, last, prev = [], None, None
    for c in checks:
        above = c["price"] >= target if strict_target else c["price"] > target
        if above:
            if not no_reset:
                last = None
            prev = c
            continue
        if last is None:
            fire = True
        else:
            ref = prev if vs_previous else last
            waited = (datetime.fromisoformat(c["at"]) - datetime.fromisoformat(last["at"])).total_seconds() / 60
            dropped = c["price"] * 100 < ref["price"] * (100 - drop) if strict_drop else c["price"] * 100 <= ref["price"] * (100 - drop)
            fire = dropped and (waited > wait if strict_wait else waited >= wait)
        if fire:
            out.append(c["at"].replace("T", " "))
            last = c
        prev = c
    return out or [watch.NONE]


MISTAKES = {"a 2% drop exactly not enough": {"strict_drop": True}, "12 hours exactly not enough": {"strict_wait": True},
            "a fare above the target never resets": {"no_reset": True},
            "the drop measured from the previous check": {"vs_previous": True},
            "a fare at the target not counted": {"strict_target": True}}
bad = False
for n, (watch_id, target, _) in CASES.items():
    expected = watch.alert_times(n, NAME, target)
    assert expected == schedule(HISTORY[watch_id]["checks"], target), n
    print(n, watch_id, target, expected)
for mistake, kw in MISTAKES.items():
    changed = [n for n, (w, t, _) in CASES.items() if schedule(HISTORY[w]["checks"], t, **kw) != schedule(HISTORY[w]["checks"], t)]
    print(f"{mistake:44} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
