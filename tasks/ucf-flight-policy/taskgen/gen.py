"""Builds a flight-policy task from the student's submission:
python3 gen.py <repo>   reads config.json beside it: {"task": "<task>", "cases": {"001": {"scenario": "<id>",
"prompt": "..."}, ...}}

Copies the student's verifier/{rules,world,scenarios}.py (and what they import) into tasks/<task>/verifiers/ with
only their relative imports made absolute, its contract.py cut to the names they use (the shared
benchmark/taskgen/handbook-template/trim_contract.py), adds booking.py (beside this file), and writes per case the booking tool's export
(search_results.csv, one row per flight), the use case and its verifier, whose RECORD is the Trip the coordinator's
message states. Checks that each verifier's EXPECTED, read back from the CSV, is the student's own answer key.

Every case's dates move with the run: the scenario's booking day is the run's date, and each other date (in the CSV,
the RECORD's fields and prose, and config.json's prompts, which hold placeholders) is counted from it."""

import ast
import calendar
import csv
import dataclasses
import importlib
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
sys.path[:0] = [str(SUB / "src"), str(SUB), str(REPO / "benchmark")]
import rundate  # noqa: E402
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

from booking import {imports}

# The Trip the coordinator's message states, its dates counted from the booking day (the run's date); the fields it
# does not touch keep the scenario's values.
RECORD = {record}
# What the message says that the Trip has no field for (the student's answer_key_inputs).
HIDDEN = {hidden}
EXPECTED, ACCEPTED = decide("{n}", RECORD, HIDDEN)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

sys.path.insert(0, str(OUT / "verifiers"))
import booking  # noqa: E402  (the copied module)

MONTHS = list(calendar.month_name)[1:]
DAYS = list(calendar.day_name)
ISO = r"20\d\d-\d\d-\d\d"
SPOKEN = rf"(?:({'|'.join(DAYS)}) )?({'|'.join(MONTHS)})(?: (\d{{1,2}})(?:-(\d{{1,2}}))?)?\b"


def steps(at, booked):
    return f"{(at - booked).days:+d}d"


def text_source(text, booked):
    """Python source for ``text`` with each date it names (YYYY-MM-DD, or [Weekday] Month [D[-D]], or a month alone)
    counted from the booking day: dated(...) and spoken(...) calls joined to the literal text between them."""
    parts, last = [], 0
    for found in re.finditer(rf"{ISO}|{SPOKEN}", text):
        parts.append(repr(text[last:found.start()]))
        last = found.end()
        if re.fullmatch(ISO, found.group()):
            parts.append(f"dated({steps(date.fromisoformat(found.group()), booked)!r})")
            continue
        weekday, month, first, second = found.groups()
        number = MONTHS.index(month) + 1
        year = booked.year + (number < booked.month - 6)
        if first is None:
            parts.append(f"spoken('{year * 12 + number - booked.year * 12 - booked.month:+d}m', '%B')")
            continue
        at = date(year, number, int(first))
        assert weekday in (None, DAYS[at.weekday()]), found.group()
        parts.append(f"spoken({steps(at, booked)!r}, {('%A %B %-d' if weekday else '%B %-d')!r})")
        if second:
            parts.append(repr("-"))
            parts.append(f"spoken({steps(date(year, number, int(second)), booked)!r}, '%-d')")
    parts.append(repr(text[last:]))
    return " + ".join(part for part in parts if part != "''") or "''"


def source(value, booked):
    """Python source for a RECORD value, its dates counted from the booking day."""
    if isinstance(value, dict):
        return "{" + ", ".join(f"{key!r}: {source(item, booked)}" for key, item in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(source(item, booked) for item in value) + "]"
    if isinstance(value, str):
        return text_source(value, booked)
    return repr(value)


def placeholder(local, booked):
    """A local YYYY-MM-DD HH:MM with its date as a placeholder counted from the booking day."""
    return f"{{{{{steps(date.fromisoformat(local[:10]), booked)}}}}}{local[10:]}"

CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", f"Fare ({booking.CURRENCY})", "Availability", "Refundable", "Direction",
          "Flight", "From", "Departs", "To", "Arrives", "Duration"]


def rows(offer, booked):
    for segment in offer.segments:
        yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
               "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No", "Outbound",
               segment.flight_number, segment.origin, placeholder(segment.depart_local, booked), segment.destination,
               placeholder(segment.arrive_local, booked),
               f"{segment.scheduled_minutes // 60}h {segment.scheduled_minutes % 60:02d}m"]


for n, spec in CONFIG["cases"].items():
    trip, offers, slots, key = answer_key(scenario(spec["scenario"]))
    assert not any(offer.return_segments or any(offer.stopover_nights) for offer in offers), n
    record = {**plain(trip), "origin": trip.origin.code, "destination": trip.destination.code}
    booked = date.fromisoformat(record["booking_date"])
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(row for offer in offers for row in rows(offer, booked))
    code = source(record, booked)
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, task=TASK, sid=spec["scenario"], record=code, imports=", ".join(sorted({"check_decision", "decide"} | set(re.findall(r"\b(dated|spoken)\(", code)))), hidden=repr(scenario(spec["scenario"]).get("answer_key_inputs", {}))), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    hidden = scenario(spec["scenario"]).get("answer_key_inputs", {})
    # Run on the booking day, the case reads back exactly the scenario's dates.
    rundate.today = booked
    importlib.reload(booking)
    verifier = {}
    exec((OUT / f"verifiers/verifier_{n}.py").read_text(encoding="utf-8").split("EXPECTED")[0], {**vars(booking)}, verifier)
    assert verifier["RECORD"] == record, n
    expected, accepted = booking.decide(n, record, hidden)
    assert expected[0] == f"Decision: {key['decision'].value}" and accepted == key["offer_ids"], (n, expected, key)
    print(n, spec["scenario"], expected, [slots[o] for o in accepted])
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
