"""Checks that each plausible mistake gives a wrong answer in some case.

    cd tasks/dependency-ordering/verifiers && uv run --project ../env python ../taskgen/mutants.py
"""

import sys

import yaml

sys.path.insert(0, ".")
from graph import cycle_exists, order_ok  # noqa: E402
from workflows import FILES, jobs  # noqa: E402

CASES = {"001": "ci.yml", "002": "release.yml", "003": "nightly.yml", "004": "pipeline.yml", "005": "monorepo.yml"}


def raw(case, workflow):
    return yaml.safe_load((FILES / case / ".github/workflows" / workflow).read_text())["jobs"]


def file_order(case, workflow):
    return ("ordered", list(raw(case, workflow)))


def string_needs_ignored(case, workflow):
    deps = {name: set(job["needs"]) if isinstance(job.get("needs"), list) else set() for name, job in raw(case, workflow).items()}
    return peel(deps)


def without_uses_jobs(case, workflow):
    deps = {name: set(job.get("needs", [])) if isinstance(job.get("needs", []), list) else {job["needs"]}
            for name, job in raw(case, workflow).items() if "uses" not in job}
    return peel({name: needs & set(deps) for name, needs in deps.items()})


def peel(deps):
    if cycle_exists(deps):
        return ("cycle", [])
    order, pending = [], {name: set(needs) for name, needs in deps.items()}
    while pending:
        ready = [name for name, needs in pending.items() if not needs]
        order += ready
        for name in ready:
            del pending[name]
        for needs in pending.values():
            needs.difference_update(ready)
    return ("ordered", order)


def all_workflow_files(case, workflow):
    merged = {}
    for path in sorted((FILES / case / ".github/workflows").iterdir()):
        for name, job in yaml.safe_load(path.read_text())["jobs"].items():
            needs = job.get("needs", [])
            merged.setdefault(name, set()).update([needs] if isinstance(needs, str) else needs)
    return ("cycle", []) if cycle_exists(merged) else ("ordered", None)


def never_cycle(case, workflow):
    return ("ordered", list(raw(case, workflow)))


def right(case, workflow, answer):
    deps = jobs(case, workflow)
    if cycle_exists(deps):
        return answer[0] == "cycle"
    return answer[0] == "ordered" and (answer[1] is None or order_ok(answer[1], deps))


MUTANTS = {"file order": file_order, "needs written as one name ignored": string_needs_ignored,
           "reusable-workflow jobs left out": without_uses_jobs, "every workflow file's jobs together": all_workflow_files,
           "never a cycle": never_cycle}
failed = False
for name, mutant in MUTANTS.items():
    wrong = [case for case, workflow in CASES.items() if not right(case, workflow, mutant(case, workflow))]
    print(f"{name}: wrong in {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
