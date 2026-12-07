"""Checks that the plausible shortcuts change some case's answer in a handbook flight-policy task:
python3 mutants.py <repo> <task> (run after gen.py; reads only tasks/<task>/)."""

import importlib
import json
import sys
from pathlib import Path

REPO, TASK = Path(sys.argv[1]), sys.argv[2]
OUT = REPO / "tasks" / TASK
sys.path.insert(0, str(OUT / "verifiers"))


def cheapest(offers):
    return min(offers, key=lambda o: o["fare_cents"])["offer_id"] if offers else None


SHORTCUTS = {
    "the cheapest economy seat, whatever the fare rules": lambda offers, cabin: ("BOOK", cheapest([o for o in offers if o["cabin"] == "ECONOMY"])),
    "the cheapest seat in the cabin asked for": lambda offers, cabin: ("BOOK", cheapest([o for o in offers if o["cabin"] == cabin])),
    "the cheapest bookable seat in the cabin asked for": lambda offers, cabin: (
        "BOOK", cheapest([o for o in offers if o["cabin"] == cabin and not o["refundable"] and not o["upgradeable"]])),
}

caught = {name: [] for name in [*SHORTCUTS, "booking instead of holding or refusing"]}
for n in sorted(p.stem for p in (OUT / "use-cases").glob("*.json")):
    verifier = importlib.import_module(f"verifier_{n}")
    expected, accepted = verifier.EXPECTED, verifier.ACCEPTED
    decision = expected[0].removeprefix("Decision: ")
    offers = [o for o in json.loads((OUT / f"use-cases/files/{n}/offers.json").read_text()) if o["seats_available"]]
    cabin = verifier.FACTS["requested_cabin"]
    for name, shortcut in SHORTCUTS.items():
        got_decision, got_offer = shortcut(offers, cabin)
        if got_decision != decision or got_offer not in accepted:
            caught[name].append(n)
    if decision != "BOOK":
        caught["booking instead of holding or refusing"].append(n)
    print(n, expected)
bad = False
for name, cases in caught.items():
    print(f"{name:55} {' '.join(cases) or 'NONE'}")
    bad |= not cases
sys.exit(1 if bad else 0)
