"""Checks that every plausible mistake changes some case's answer. Run from the worktree after gen.py:
python3 mutants.py [run date]"""

import importlib
import sys
from datetime import date
from pathlib import Path

OUT = Path.cwd() / "tasks/defra-flight-policy"
sys.path[:0] = [str(OUT / "verifiers"), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if sys.argv[1:] else date.today()  # the run's date the cases render for
import booking  # noqa: E402


def cheapest(offers):
    return min(offers, key=lambda o: o.fare_cents).offer_id if offers else None


def cabin(offers, name):
    return [o for o in offers if o.cabin.value == name]


def in_time(offers, facts):
    return [o for o in offers if o.segments[-1].arrive_local <= facts["business_starts"]]


SHORTCUTS = {
    "the cheapest economy seat, landing in time or not": lambda o, f: ("book", cheapest(cabin(o, "ECONOMY"))),
    "the cheapest seat in the cabin asked for": lambda o, f: ("book", cheapest(cabin(o, f["requested_cabin"]))),
    "business whenever asked, economy otherwise": lambda o, f: (
        "book", cheapest(in_time(cabin(o, "BUSINESS" if f["requested_cabin"] != "ECONOMY" else "ECONOMY"), f))),
    "10 hours counted as over 10 hours, with the manager's yes": lambda o, f: (
        "book", cheapest(in_time(cabin(o, "BUSINESS"), f))) if o[0].flying_minutes >= 600 and any(
        s["subject"] == "BUSINESS_CLASS" and s["outcome"] == "GIVEN" for s in f["sign_offs"]) else None,
    "the cheapest flight home instead of the first, when unsafe": lambda o, f: (
        "book", cheapest(cabin(o, "ECONOMY"))) if f["feels_unsafe"] else None,
}

caught = {name: [] for name in [*SHORTCUTS, "booking instead of holding for an awaited sign-off"]}
for n in sorted(p.stem for p in (OUT / "use-cases").glob("*.json")):
    verifier = importlib.import_module(f"verifier_{n}")
    offers = [o for o in booking.read_offers(n) if o.seats_available]
    decision = verifier.EXPECTED[0].removeprefix("Decision: ")
    for name, shortcut in SHORTCUTS.items():
        guess = shortcut(offers, verifier.FACTS)
        if guess and (guess[0] != decision or guess[1] not in verifier.ACCEPTED):
            caught[name].append(n)
    if decision == "hold":
        caught["booking instead of holding for an awaited sign-off"].append(n)
for name, cases in caught.items():
    print(f"{name}: {cases}")
    assert cases, name
print("every shortcut changes some case's answer")
