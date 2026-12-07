"""Builds a flight-policy task from the student's submission:
python3 gen.py <repo>   reads config.json beside it: {"task": "<task>", "cases": {"001": {"scenario": "<id>",
"prompt": "..."}, ...}}

Copies the student's verifier/{rules,world,scenarios}.py (and what they import) into tasks/<task>/verifiers/ with
only their relative imports made absolute, its contract.py cut to the names they use (the shared
benchmark/taskgen/handbook-template/trim_contract.py), adds booking.py (beside this file), and writes per case the booking tool's export
(search_results.csv, one row per flight), the use case and its verifier, whose RECORD is the Trip the coordinator's
message states. Checks that each verifier's EXPECTED, read back from the CSV, is the student's own answer key."""

import ast
import csv
import dataclasses
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from enum import Enum
from pathlib import Path

REPO = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
TASK = CONFIG["task"]
SUB = REPO / "submissions" / TASK
OUT = REPO / "tasks" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
todo, done = ["rules", "world", "scenarios"], set()
while todo:
    name = todo.pop()
    if name in done:
        continue
    done.add(name)
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    todo += re.findall(r"^from \.(\w+) import", text, re.M) + re.findall(r"^from \. import (\w+)", text, re.M)
    text = re.sub(r"^from \. import (\w+)", r"import \1", text, flags=re.M)
    text = re.sub(r"^from \.(\w+) import", r"from \1 import", text, flags=re.M)
    (OUT / "verifiers" / f"{name}.py").write_text(text, encoding="utf-8")
shutil.copy(HERE / "booking.py", OUT / "verifiers" / "booking.py")
used = sorted({alias.name for module in [*done, "booking"]
               for node in ast.walk(ast.parse((OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8")))
               if isinstance(node, ast.ImportFrom) and node.module == "contract" for alias in node.names})
subprocess.run([sys.executable, str(HERE.parents[2] / "benchmark/taskgen/handbook-template/trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers" / "contract.py"), *used], check=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value):
        return {field.name: plain(getattr(value, field.name)) for field in dataclasses.fields(value)}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


VERIFIER = '''"""Use case {n} of {task}: the student's scenario {sid}."""

from booking import check_decision, dated, decide

# The Trip the coordinator's message states; the fields it does not touch keep the scenario's values.
RECORD = {record}
EXPECTED, ACCEPTED = decide("{n}", RECORD)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

sys.path[:0] = [str(OUT / "verifiers"), str(REPO / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.today()  # every case's dates move with the run; the check below decides them for today
import booking  # noqa: E402  (the copied module)

CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", f"Fare ({booking.CURRENCY})", "Availability", "Refundable", "Direction",
          "Flight", "From", "Departs", "To", "Arrives", "Duration"]


def steps(text, anchor):
    """A date's placeholder steps, counted from the booking day (the run's date)."""
    days = (date.fromisoformat(text) - date.fromisoformat(anchor)).days
    return f"+{days}d" if days >= 0 else f"{days}d"


def relative(value, anchor):
    """A CSV cell with each YYYY-MM-DD date written as a placeholder counted from anchor."""
    return re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda found: "{{" + steps(found.group(), anchor) + "}}", value)


def record_text(record):
    """RECORD as the verifier writes it: each date, maybe with a time after it, as dated(steps) from the booking day."""
    return re.sub(r"'(\d{4}-\d{2}-\d{2})( \d\d:\d\d)?'", lambda found: f"dated('{steps(found.group(1), record['booking_date'])}')"
                  + (f" + '{found.group(2)}'" if found.group(2) else ""), repr(record))


def rows(offer, anchor):
    for segment in offer.segments:
        yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
               "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No", "Outbound",
               segment.flight_number, segment.origin, relative(segment.depart_local, anchor), segment.destination,
               relative(segment.arrive_local, anchor),
               f"{segment.scheduled_minutes // 60}h {segment.scheduled_minutes % 60:02d}m"]


for n, spec in CONFIG["cases"].items():
    trip, offers, slots, key = answer_key(scenario(spec["scenario"]))
    assert not any(offer.return_segments or any(offer.stopover_nights) for offer in offers), n
    record = {**plain(trip), "origin": trip.origin.code, "destination": trip.destination.code}
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(row for offer in offers for row in rows(offer, record["booking_date"]))
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, task=TASK, sid=spec["scenario"], record=record_text(record)), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    expected, accepted = booking.decide(n, eval(record_text(record), {"dated": booking.dated}))
    assert expected[0] == f"Decision: {key['decision'].value}" and accepted == key["offer_ids"], (n, expected, key)
    print(n, spec["scenario"], expected, [slots[o] for o in accepted])
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
