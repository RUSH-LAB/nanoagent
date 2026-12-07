"""Builds iucn-flight-policy from config.json beside it. Run from the worktree: python3 gen.py

Copies the student's contract types and verifier/{rules,world,scenarios}.py into tasks/iucn-flight-policy/verifiers/
with only their relative imports made absolute, adds booking.py, and writes per case the booking tool's export
(search_results.csv, one row per flight), the use case, whose message holds the trip's facts, and its verifier. Checks
that each verifier's EXPECTED is the student's own answer key for the scenario."""

import ast
import csv
import dataclasses
import json
import re
import shutil
import subprocess
import sys
import types
from enum import Enum
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = "iucn-flight-policy"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
stub = types.ModuleType("slimconfig")
stub.Output = object
sys.modules["slimconfig"] = stub
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

KEYS = {}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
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
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers" / "contract.py"), *used], check=True)


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value):
        return {field.name: plain(getattr(value, field.name)) for field in dataclasses.fields(value)}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


VERIFIER = '''"""Use case {n} of {task}: the student's scenario {sid}."""

from booking import check_decision, decide

# What the coordinator's message says about the trip, as the student's Trip (airports by code; the purpose in words and
# the notes are not used by the rules).
FACTS = {facts}
EXPECTED, ACCEPTED = decide("{n}", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

for n, spec in CONFIG["cases"].items():
    trip, offers, slots, key = answer_key(scenario(spec["scenario"]))
    facts = plain(trip)
    facts["origin"], facts["destination"] = trip.origin.code, trip.destination.code
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "search_results.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Option", "Airline", "Cabin", "Fare (CHF)", "Availability", "Refundable", "Direction", "Flight",
                         "From", "Departs", "To", "Arrives", "Duration"])
        for o in offers:
            for s in o.segments:
                writer.writerow([o.offer_id, o.carrier, CABIN[o.cabin.value], f"{o.fare_cents // 100}.{o.fare_cents % 100:02d}",
                                 "Available" if o.seats_available else "Sold out", "Yes" if o.refundable else "No",
                                 "Outbound", s.flight_number, s.origin, s.depart_local, s.destination, s.arrive_local,
                                 duration(s.scheduled_minutes)])
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, task=TASK, sid=spec["scenario"], facts=repr(facts)), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    KEYS[n] = [key["decision"].value, key["offer_ids"]]
    print(n, spec["scenario"], key["decision"].value, key["offer_ids"])

# Each verifier, run on the task's own copied modules, must give the student's answer key.
script = ("import importlib, json, sys; sys.path.insert(0, 'verifiers'); print(json.dumps({n: (lambda v: "
          "[v.EXPECTED[0], v.ACCEPTED])(importlib.import_module(f'verifier_{n}')) for n in sys.argv[1:]}))")
got = json.loads(subprocess.run([sys.executable, "-c", script, *KEYS], cwd=OUT, capture_output=True, text=True, check=True).stdout)
word = {"BOOK": "book", "REFUSE": "refuse", "FLAG_FOR_APPROVAL": "hold"}
for n, (decision, accepted) in KEYS.items():
    assert got[n] == [f"Decision: {word[decision]}", accepted], (n, got[n], decision, accepted)
print("every verifier gives the student's answer key")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
