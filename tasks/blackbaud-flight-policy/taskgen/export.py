"""Turns the task's old offers.json files (as committed at ae2cb9da) into the booking tool's export, search_results.csv,
in the column form of the other flight tasks, and writes each verifier with the old trip record's facts as RECORD (what
the coordinator's message now says). Then checks that the new booking.py reads every case into exactly the Trip and
Offers the old trip.json and offers.json gave, and that rules.solve answers the same.

    python3 export.py <repo root> <copy of the old task folder> [write]
"""

import csv
import importlib
import io
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

TASK = Path(__file__).resolve().parents[1].name
REPO = Path(sys.argv[1])
OLD = Path(sys.argv[2])
OUT = REPO / "tasks" / TASK
COMMIT = "ae2cb9da"
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]
CASES = ["001", "002", "003", "004", "005"]
ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def steps(text, anchor):
    """A date's placeholder steps, counted from the booking day (the run's date)."""
    days = (date.fromisoformat(text) - date.fromisoformat(anchor)).days
    return f"+{days}d" if days >= 0 else f"{days}d"


def committed(path):
    return subprocess.run(["git", "-C", str(REPO), "show", f"{COMMIT}:tasks/{TASK}/{path}"], check=True,
                          capture_output=True, text=True).stdout


def old(case, name):
    return json.loads(committed(f"use-cases/files/{case}/{name}"))


def export(offers):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(HEADER)
    for offer in offers:
        assert offer["trip_type"] == "ONE_WAY" and not offer["return_segments"]
        cabin = CABIN[offer["cabin"]] + (" (upgradeable)" if offer.get("upgradeable") else "")
        for segment in offer["segments"]:
            minutes = segment["scheduled_minutes"]
            writer.writerow([offer["offer_id"], offer["carrier"], cabin, f"{offer['fare_cents'] / 100:.2f}",
                             "Available" if offer["seats_available"] else "Sold out", "Yes" if offer["refundable"] else "No",
                             "Outbound", segment["flight_number"], segment["origin"], segment["depart_local"],
                             segment["destination"], segment["arrive_local"], f"{minutes // 60}h {minutes % 60:02d}m"])
    return out.getvalue()


def facts(case):
    namespace = {}
    exec(committed(f"verifiers/verifier_{case}.py").split("EXPECTED")[0].split("\n\n", 2)[2], namespace)
    return namespace["FACTS"]


VERIFIER = '''"""Use case {case} of {task}: {about}"""

from booking import check_decision, dated, decide

# What the coordinator's message says about the traveller and the trip.
RECORD = {record}
EXPECTED, ACCEPTED = decide("{case}", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''


def write(about):
    for case in CASES:
        folder = OUT / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        record = {**old(case, "trip.json"), **facts(case)}
        anchor = record["booking_date"]
        csv_text = ISO.sub(lambda found: "{{" + steps(found.group(), anchor) + "}}", export(old(case, "offers.json")))
        (folder / "search_results.csv").write_text(csv_text, encoding="utf-8")
        record["origin"], record["destination"] = record["origin"]["code"], record["destination"]["code"]
        record.pop("upgradeable_fares", None)
        lines = ["{"] + [f"    {key!r}: {value!r}," for key, value in record.items()] + ["}"]
        lines = [re.sub(r"'(\d{4}-\d{2}-\d{2})'", lambda found: f"dated('{steps(found.group(1), anchor)}')", line) for line in lines]
        text = VERIFIER.format(case=case, task=TASK, about=about[case], record="\n".join(lines))
        (OUT / f"verifiers/verifier_{case}.py").write_text(text, encoding="utf-8")


def loaded(folder, case, argument):
    for name in ["booking", "contract", "rules", "scenarios", "world"] + [f"verifier_{n}" for n in CASES]:
        sys.modules.pop(name, None)
    sys.path.insert(0, str(folder / "verifiers"))
    try:
        booking = importlib.import_module("booking")
        trip, offers = booking.load(case, argument(case))
        answer = importlib.import_module("rules").solve(trip, offers, {})
        return repr(trip), repr(offers), answer["decision"].value, sorted(answer["offer_ids"])
    finally:
        sys.path.pop(0)


def same():
    for case in CASES:
        before = loaded(OLD, case, facts)
        after = loaded(OUT, case, lambda n: importlib.import_module(f"verifier_{n}").RECORD)
        for what, a, b in zip(["trip", "offers", "decision", "accepted offers"], before, after):
            assert a == b, f"case {case}: the {what} differ\n{a}\n{b}"
        print(f"case {case}: same trip, offers and answer: {after[2]} {after[3]}")


if __name__ == "__main__":
    if sys.argv[3:] == ["write"]:
        write(json.loads((Path(__file__).resolve().parent / "about.json").read_text()))
    same()
