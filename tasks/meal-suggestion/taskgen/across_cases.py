"""Every plausible mistake (gen2.mutants) must change the answer of at least one case: print, per mistake, the cases
whose answer it changes, and fail if any mistake changes none."""

import json
from pathlib import Path

from gen2 import TASK, degenerate, mutants

HERE = Path(__file__).parent
changed = {}
for case in ["001", "002", "003", "004", "005"]:
    goals = json.load(open(HERE / f"final_{case}.json"))["goals"]
    found = json.load(open(HERE / f"final_{case}.json"))["case"]
    expected, out = mutants(TASK / "use-cases/files" / case, goals, found)
    bad = set(degenerate(expected, out))
    for name in out:
        changed.setdefault(name, [])
        if name not in bad:
            changed[name].append(case)
for name, cases in changed.items():
    print(f"{name}: changes {', '.join(cases) or 'NO CASE'}")
assert all(changed.values()), [name for name, cases in changed.items() if not cases]
print("every mistake changes some case's answer")
