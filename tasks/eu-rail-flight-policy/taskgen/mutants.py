"""Checks that each plausible shortcut changes some case's answer in a flight-policy task:
python3 mutants.py <repo> <task> [run date] (run after gen.py; reads only tasks/<task>/)."""

import importlib
import sys
from datetime import date
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks" / sys.argv[2]
sys.path[:0] = [str(OUT / "verifiers"), str(Path(sys.argv[1]) / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[3]) if sys.argv[3:] else date.today()  # the run's date the cases render for
from booking import read_offers  # noqa: E402


def cheapest(offers):
    return min(offers, key=lambda offer: offer.fare_cents).offer_id if offers else None


def economy(offers):
    return [offer for offer in offers if offer.cabin.value == "ECONOMY" and offer.seats_available]


SHORTCUTS = {
    "the cheapest economy seat": lambda offers, cabin: cheapest(economy(offers)),
    "the cheapest seat in the cabin asked for": lambda offers, cabin: cheapest(
        [o for o in offers if o.cabin.value == cabin and o.seats_available]),
    "the cheapest nonstop economy seat": lambda offers, cabin: cheapest([o for o in economy(offers) if o.stops == 0]),
}

for name, shortcut in SHORTCUTS.items():
    changed = []
    for case in ["001", "002", "003", "004", "005"]:
        verifier = importlib.import_module(f"verifier_{case}")
        got = shortcut(read_offers(case), verifier.RECORD["requested_cabin"])
        if verifier.EXPECTED[0] != "Decision: BOOK" or got not in verifier.ACCEPTED:
            changed.append(case)
    print(f"{name}: changes cases {changed}")
    assert changed, name
