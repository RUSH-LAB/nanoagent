"""Builds dollar-general-flight-policy (benchmark/taskgen/handbook-template/gen.py, with this handbook's request fields and no
upgradeable-fare rule) from its config:
.venv/bin/python gen.py <repo> <task>   reads tasks/<task>/taskgen/config.json:
{"cases": {"001": {"scenario": "<id>", "prompt": "..."}, ...}}

Copies the student's contract.py and verifier/{rules,world,scenarios}.py (and what they import) into
tasks/<task>/verifiers/ with only their relative imports made absolute, adds booking.py, and writes per case the
travel system's trip record (trip.json), the search (offers.json), the use case and its verifier. Checks that each
verifier's EXPECTED is the student's own answer key for the scenario."""

import dataclasses
import json
import re
import shutil
import subprocess
import sys
from enum import Enum
from pathlib import Path

REPO, TASK = Path(sys.argv[1]), sys.argv[2]
HERE = Path(__file__).resolve().parent
SUB = REPO / "submissions" / TASK
OUT = REPO / "tasks" / TASK
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

REQUEST_FIELDS = ("requested_cabin", "requested_routing", "requested_time", "requested_time_is_arrival",
                  "preferred_airline", "personal_travel_date", "late_booking_reason")

# The solver: the student's verifier modules, relative imports made absolute.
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
# contract.py cut to the names the copied modules import, with no slimconfig (a task env lists only PyPI packages
# the job needs).
used = sorted({name.strip() for module in [*done, "booking"] for line in re.findall(
    r"^from contract import (\([^)]*\)|.+)$", (OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8"), re.M)
    for name in line.strip("()").split(",") if name.strip()})
subprocess.run([sys.executable, str(HERE.parents[2] / "benchmark/taskgen/handbook-template/trim_contract.py"), str(SUB / "contract.py"),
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

# What the traveller's request, quoted in the prompt, asks for.
FACTS = {facts}
EXPECTED, ACCEPTED = decide("{n}", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
'''

sys.path.insert(0, str(OUT / "verifiers"))
for n, spec in CONFIG["cases"].items():
    data = scenario(spec["scenario"])
    trip, offers, slots, key = answer_key(data)
    record = {name: value for name, value in plain(trip).items() if name not in REQUEST_FIELDS}
    listed = [plain(offer) for offer in offers]
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "trip.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    (folder / "offers.json").write_text(json.dumps(listed, indent=2) + "\n", encoding="utf-8")
    facts = {name: plain(getattr(trip, name)) for name in REQUEST_FIELDS}
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, task=TASK, sid=spec["scenario"], facts=repr(facts)), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"trip.json": f"use-cases/files/{n}/trip.json", "offers.json": f"use-cases/files/{n}/offers.json"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    import booking  # noqa: E402  (the copied module, after the files exist)

    expected, accepted = booking.decide(n, facts)
    assert expected[0] == f"Decision: {key['decision'].value}" and accepted == key["offer_ids"], (n, expected, key)
    print(n, spec["scenario"], expected, [slots[o] for o in accepted])
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
