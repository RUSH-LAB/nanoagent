"""Builds tasks/vc-graph-builder. Run from the worktree: python3 gen.py

Each case attaches the student's 40-company snapshot of the YC Startup Directory (src/plugin/data/companies.json) as
the analyst's directory export, companies.csv (the same export as vc-query-evaluator), and names the companies to put
in a knowledge graph, in the analyst's order. An attached export is fixed, so its answer does not change though the
live directory does. The student's verifier/rules.py graph(), copied unchanged, gives every edge. Then checks every
plausible mistake changes some case's answer."""

import csv
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/vc-graph-builder"
OUT = Path.cwd() / "tasks/vc-graph-builder"
EXPORT = "use-cases/files/001/companies.csv"
DATA = json.loads((SUB / "src/plugin/data/companies.json").read_text(encoding="utf-8"))

# case -> (companies in the analyst's order, prompt)
CASES = {
    "001": (["DoorDash", "Instacart", "Benchling", "Amplitude", "Segment"],
            "I'm loading part of our YC watchlist into a graph tool. For DoorDash, Instacart, Benchling, Amplitude "
            "and Segment, give me the edge list from the attached YC export: batches, locations, industries and who "
            "competes with whom."),
    "002": (["Airbnb"],
            "Starting small to test the import. Just Airbnb for now: what edges does it get, using the YC company "
            "export I attached?"),
    "003": (["Benchling", "Amplitude", "Casetext", "Codecademy", "Clipboard"],
            "Next batch for the graph: Benchling, Amplitude, Casetext, Codecademy and Clipboard. Edge list please, "
            "from the attached export. Several of them are B2B, so I'm curious which ones end up as competitors."),
    "004": (["Heap", "Segment", "Amplitude"],
            "Analytics cluster for the graph, in this order: Heap, Segment, Amplitude. Can you build the edges from "
            "the YC export attached?"),
    "005": (["GitLab", "PagerDuty", "Algolia", "Bird", "Cruise", "Embark Trucks", "Coinbase", "Brex"],
            "Bigger one. Using the attached YC directory export, build the graph edges for GitLab, PagerDuty, "
            "Algolia, Bird, Cruise, Embark Trucks, Coinbase and Brex, in that order."),
}
VERIFIER = '''"""Use case {n} of vc-graph-builder: {names}."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve({names!r})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
(OUT / EXPORT).parent.mkdir(parents=True)
with open(OUT / EXPORT, "w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["Name", "Batch", "Location", "Industries", "Tagline"])
    writer.writerows([c["name"], c["batch"], c["location"], "; ".join(c["industries"]), c["tagline"].strip()]
                     for c in DATA)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
shutil.copy(HERE / "kgraph.py", OUT / "verifiers/kgraph.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (names, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, names=names), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"companies.csv": EXPORT}},
        indent=2) + "\n", encoding="utf-8")
    print(n, len(importlib.import_module(f"verifier_{n}").EXPECTED), "edges")

import kgraph  # noqa: E402

ORDER = [c["name"] for c in DATA]


# The plausible mistakes; each must change some case's answer.
def answer(names, competes=None, both_ways=False, first_tag_only=False, order=None):
    listed = kgraph.companies(sorted(names, key=order) if order else names)
    lines = []
    for c in listed:
        lines += [f"{c['name']} | IN_BATCH | {c['batch']}", f"{c['name']} | LOCATED_IN | {c['location']}"]
        lines += [f"{c['name']} | IN_INDUSTRY | {tag}" for tag in c["industries"][:1 if first_tag_only else None]]
    same = competes or (lambda a, b: len(a) > 1 and len(b) > 1 and a[1] == b[1])
    for i, a in enumerate(listed):
        for b in listed[i + 1:]:
            if same(a["industries"], b["industries"]):
                lines.append(f"{a['name']} | COMPETES_WITH | {b['name']}")
                if both_ways:
                    lines.append(f"{b['name']} | COMPETES_WITH | {a['name']}")
    return sorted(set(lines))


MISTAKES = {
    "competitors by the main industry": dict(competes=lambda a, b: a[0] == b[0]),
    "each competition written both ways": dict(both_ways=True),
    "only the first industry tag linked": dict(first_tag_only=True),
    "competition directed in the export's order, not the analyst's": dict(order=ORDER.index),
}
for n, (names, _) in CASES.items():
    assert answer(names) == sorted(importlib.import_module(f"verifier_{n}").EXPECTED), n
for mistake, settings in MISTAKES.items():
    caught = [n for n, (names, _) in CASES.items()
              if answer(names, **settings) != sorted(importlib.import_module(f"verifier_{n}").EXPECTED)]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
