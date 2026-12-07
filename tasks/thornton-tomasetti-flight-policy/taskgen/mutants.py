"""Checks that every plausible mistake changes some case's answer. Run from the worktree after gen.py:
python3 mutants.py [run date]"""

import importlib
import sys
from datetime import date
from pathlib import Path

OUT = Path.cwd() / "tasks/thornton-tomasetti-flight-policy"
sys.path[:0] = [str(OUT / "verifiers"), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()  # the run's date
import booking  # noqa: E402


def cheapest(offers, cabin, nonstop=False):
    pool = [o for o in offers if o.cabin.value == cabin and o.seats_available and (o.stops == 0 or not nonstop)]
    return min(pool, key=lambda o: o.fare_cents).offer_id if pool else None


def lowest(offers):
    return min(o.fare_cents for o in offers if o.seats_available)


def business(offers):
    return min(o.fare_cents for o in offers if o.seats_available and o.cabin.value == "BUSINESS")


SHORTCUTS = {
    "business on any sign-off for it, whoever gave it": lambda o, f: ("book", cheapest(o, "BUSINESS")) if (
        f["sign_offs"]) else None,
    "the 10% window read from the rounded percentage": lambda o, f: ("book", cheapest(o, "BUSINESS")) if (
        f["requested_cabin"] == "BUSINESS" and round(business(o) / lowest(o), 2) <= 1.10) else None,
    "the long-flight sign-off used without a client meeting or a long flight in the last 30 days": lambda o, f: (
        "book", cheapest(o, "BUSINESS")) if any(s["role"] == "MANAGING_PRINCIPAL" for s in f["sign_offs"]) else None,
    "the nonstop booked because it was asked for": lambda o, f: ("book", cheapest(o, "ECONOMY", nonstop=True)) if (
        f["requested_routing"] == "NONSTOP") else None,
    "the cheapest seat, ignoring what the cheaper flight would cost in overtime and hotel": lambda o, f: (
        "book", cheapest(o, "ECONOMY")) if f["extra_costs_if_cheapest_cents"] else None,
}

caught = {name: [] for name in SHORTCUTS}
for n in sorted(p.stem for p in (OUT / "use-cases").glob("*.json")):
    verifier = importlib.import_module(f"verifier_{n}")
    offers = booking.read_offers(n)
    decision = verifier.EXPECTED[0].removeprefix("Decision: ")
    for name, shortcut in SHORTCUTS.items():
        guess = shortcut(offers, verifier.FACTS)
        if guess and (guess[0] != decision or guess[1] not in verifier.ACCEPTED):
            caught[name].append(n)
for name, cases in caught.items():
    print(f"{name}: {cases}")
    assert cases, name
print("every shortcut changes some case's answer")
