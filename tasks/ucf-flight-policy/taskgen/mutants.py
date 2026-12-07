"""Checks that each plausible shortcut changes some case's answer in a flight-policy task:
python3 mutants.py <repo> <task> (run after gen.py; reads only tasks/<task>/)."""

import importlib
import sys
from datetime import date
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks" / sys.argv[2]
sys.path[:0] = [str(OUT / "verifiers"), str(Path(sys.argv[1]) / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.today()  # the cases' dates move with the run: any run date gives the same answers
from booking import read_offers  # noqa: E402


def cheapest(offers):
    return min(offers, key=lambda offer: offer.fare_cents).offer_id if offers else None


def economy(offers):
    return [offer for offer in offers if offer.cabin.value == "ECONOMY" and offer.seats_available]


SHORTCUTS = {
    "the cheapest economy seat": lambda offers, cabin, record: cheapest(economy(offers)),
    "the cheapest seat in the cabin asked for": lambda offers, cabin, record: cheapest(
        [o for o in offers if o.cabin.value == cabin and o.seats_available]),
    "the cheapest economy seat on the day asked for": lambda offers, cabin, record: cheapest(
        [o for o in economy(offers) if o.segments[0].depart_local[:10] == record["travel_date"]]),
    "the credit's airline whenever the traveller has a credit": lambda offers, cabin, record: cheapest(
        [o for o in economy(offers) if o.carrier in {c["airline"] for c in record["airline_credits"]}]
        or economy(offers)),
    "the cheapest nonstop economy seat": lambda offers, cabin, record: cheapest([o for o in economy(offers) if o.stops == 0]),
}

for name, shortcut in SHORTCUTS.items():
    changed = []
    for case in ["001", "002", "003", "004", "005"]:
        verifier = importlib.import_module(f"verifier_{case}")
        got = shortcut(read_offers(case), verifier.RECORD["requested_cabin"], verifier.RECORD)
        if verifier.EXPECTED[0] != "Decision: BOOK" or got not in verifier.ACCEPTED:
            changed.append(case)
    print(f"{name}: changes cases {changed}")
    assert changed, name
