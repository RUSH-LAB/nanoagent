"""Builds enisa-flight-policy from config.json beside it (adapted from benchmark/taskgen/handbook-template/gen.py: this handbook's
request facts differ and its offers carry no fare rules). Run from the worktree: python3 gen.py

Copies the student's contract types and verifier/{rules,world,scenarios}.py into tasks/enisa-flight-policy/verifiers/
with only their relative imports made absolute, adds booking.py, and writes per case the travel system's trip record
(trip.json), the booking tool's search (offers.json), the use case and its verifier. Checks that each verifier's
EXPECTED is the student's own answer key for the scenario."""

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
TASK = "enisa-flight-policy"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
stub = types.ModuleType("slimconfig")
stub.Output = object
sys.modules["slimconfig"] = stub
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

# What the traveller's request says, told in the prompt; the rest of the Trip is the travel system's record.
REQUEST_FIELDS = ("requested_cabin", "wants_changeable_fare", "prefers_nonstop")
KEYS = {}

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
used = sorted({name.strip() for module in [*done, "booking"] for line in re.findall(
    r"^from contract import (\([^)]*\)|.+)$", (OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8"), re.M)
    for name in line.strip("()").split(",") if name.strip()})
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


VERIFIER = '''"""Use case {n} of {task}: the student's scenario {sid}."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {facts}
EXPECTED, ACCEPTED = decide("{n}", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

for n, spec in CONFIG["cases"].items():
    trip, offers, slots, key = answer_key(scenario(spec["scenario"]))
    record = {name: value for name, value in plain(trip).items() if name not in REQUEST_FIELDS}
    facts = {name: plain(getattr(trip, name)) for name in REQUEST_FIELDS}
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "trip.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "offers.json").write_text(json.dumps([plain(o) for o in offers], indent=2) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, task=TASK, sid=spec["scenario"], facts=repr(facts)), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"trip.json": f"use-cases/files/{n}/trip.json", "offers.json": f"use-cases/files/{n}/offers.json"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    KEYS[n] = [key["decision"].value, key["offer_ids"]]
    print(n, spec["scenario"], key["decision"].value, key["offer_ids"], [r.value for r in key["reason_codes"]], facts)
    for o in offers:
        print("   ", o.offer_id, o.carrier, o.cabin.value, o.fare_cents, o.stops, o.flying_minutes, o.elapsed_minutes,
              o.seats_available, o.segments[0].depart_local, o.segments[-1].arrive_local)

# Each verifier, run on the task's own copied modules, must give the student's answer key.
script = ("import importlib, json, sys; sys.path.insert(0, 'verifiers'); print(json.dumps({n: (lambda v: "
          "[v.EXPECTED[0], v.ACCEPTED])(importlib.import_module(f'verifier_{n}')) for n in sys.argv[1:]}))")
got = json.loads(subprocess.run([sys.executable, "-c", script, *KEYS], cwd=OUT, capture_output=True, text=True, check=True).stdout)
word = {"BOOK": "BOOK", "REFUSE": "REFUSE", "FLAG_FOR_APPROVAL": "HOLD"}
for n, (decision, accepted) in KEYS.items():
    assert got[n] == [f"Decision: {word[decision]}", accepted], (n, got[n], decision, accepted)
print("every verifier gives the student's answer key")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
