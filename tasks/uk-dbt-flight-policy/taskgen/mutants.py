"""No-degenerate check: each mutant is policy.py with one rule skipped or misapplied; it must change some case's answer.
Usage: python mutants.py <task folder>."""

import importlib.util
import sys
from pathlib import Path

T = Path(sys.argv[1])
SRC = (T / "verifiers/policy.py").read_text()
ZONE = {"HND": "Asia/Tokyo", "NRT": "Asia/Tokyo", "LHR": "Europe/London", "EDI": "Europe/London", "HEL": "Europe/Helsinki",
        "AMS": "Europe/Amsterdam", "CDG": "Europe/Paris", "FRA": "Europe/Berlin", "DXB": "Asia/Dubai", "IST": "Europe/Istanbul",
        "DOH": "Asia/Qatar", "HKG": "Asia/Hong_Kong"}
MUTANTS = {
    "trip home not refused": [('    if request.get("home"):\n        return ("REFUSE", None)\n', "")],
    "personal time ignored": [('    work = request.get("work_only_date")', "    work = None")],
    "work-only date taken always": [('    if work and cheapest(find("ECONOMY", origin, when))["fare_cents"] > cheapest(find("ECONOMY", origin, work))["fare_cents"]:',
                                     "    if work:")],
    "train ignored": [('request.get("train")', "None")],
    "train: 120-minute connection ignored": [("timedelta(minutes=120)", "timedelta(minutes=0)")],
    "train: tie keeps the flight": [('["fare_cents"] >= train["fare_cents"]', '["fare_cents"] > train["fare_cents"]')],
    "first class booked as first": [('if asked in ("FIRST", "BUSINESS"):', 'if asked == "BUSINESS":')],
    "business without the 10-hour limit": [("if over(offer, 600)]", "]")],
    "business form not needed": [('if form == "BUSINESS" else', "if True else")],
    "flights of a connection added": [('return all(segment["scheduled_minutes"] > minutes for segment in offer["segments"])',
                                       'return sum(segment["scheduled_minutes"] for segment in offer["segments"]) > minutes')],
    "exactly the limit counts as over": [('segment["scheduled_minutes"] > minutes', 'segment["scheduled_minutes"] >= minutes')],
    "over when any flight is": [('return all(segment["scheduled_minutes"] > minutes', 'return any(segment["scheduled_minutes"] > minutes')],
    "director's note not needed": [("if director else", "if True else")],
    "mixed premium offer not flagged": [('        if mixed:\n            return ("FLAG_FOR_APPROVAL", mixed["offer_id"])\n', "")],
    "no premium step-up when economy is sold out": [('or (asked == "ECONOMY" and not economy and not flexible)', "")],
    "flexible date not used": [("    if flexible:\n        return quotes(cheapest(find(\"ECONOMY\", origin, None)), offers)\n", "")],
    "three quotes skipped": [('"BOOK" if len(carriers) >= 3 else', '"BOOK" if True else')],
    "quotes counted on any date": [("and day(offer) == day(booked) and", "and")],
    # The export gives local times only: the mistake converts the first departure to UTC (each airport's real zone).
    "UTC date used": [("from datetime import datetime, timedelta\n", "from datetime import datetime, timedelta, timezone\nfrom zoneinfo import ZoneInfo\n"),
                      ('return offer["segments"][0]["depart_local"][:10]',
                       'return datetime.fromisoformat(offer["segments"][0]["depart_local"]).replace(tzinfo=ZoneInfo(ZONE[offer["segments"][0]["origin"]]))'
                       '.astimezone(timezone.utc).strftime("%Y-%m-%d")\n\n\nZONE = ' + repr(ZONE))],
    "tie: earlier departure before fewer flights": [('(offer["fare_cents"], len(offer["segments"]), offer["segments"][0]["depart_local"])',
                                                     '(offer["fare_cents"], offer["segments"][0]["depart_local"], len(offer["segments"]))')],
}
SOLD_OUT = ('if offer["seats_available"]]', "]")
MUTANTS["sold-out offers counted"] = [SOLD_OUT]


def load(src, name):
    path = T / f"verifiers/_{name}.py"
    path.write_text(src)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        path.unlink()


def facts(case):
    src = (T / f"verifiers/verifier_{case}.py").read_text()
    return eval(src[src.index("FACTS = {"):src.index("EXPECTED")].split("=", 1)[1])


CASES = [f"00{i}" for i in range(1, 6)]
base = load(SRC, "policy_base")
want = {c: base.solve(c, facts(c)) for c in CASES}
bad = 0
for name, edits in MUTANTS.items():
    src = SRC
    for old, new in edits:
        assert src.count(old) == 1, (name, old)
        src = src.replace(old, new)
    mod = load(src, "policy_mut")
    changes = []
    for c in CASES:
        try:
            got = mod.solve(c, facts(c))
        except Exception:
            got = None
        changes.append(sum(a != b for a, b in zip(got, want[c])) if got else len(want[c]))
    ok = any(changes)
    bad += not ok
    print("OK " if ok else "BAD", name, changes)
print("all mutants caught" if not bad else f"{bad} mutants change no case")
