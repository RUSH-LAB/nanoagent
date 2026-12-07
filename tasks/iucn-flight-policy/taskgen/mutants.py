"""Checks that every plausible mistake changes some case's answer. Run from the worktree after gen.py:
python3 mutants.py"""

import importlib
import sys
from pathlib import Path

OUT = Path.cwd() / "tasks/iucn-flight-policy"
sys.path.insert(0, str(OUT / "verifiers"))
import booking  # noqa: E402


def cheapest(offers, cabin):
    pool = [o for o in offers if o.cabin.value == cabin]
    return min(pool, key=lambda o: o.fare_cents).offer_id if pool else None


def asked_for(offers, facts):
    return ("book", cheapest(offers, facts["requested_cabin"]))


SHORTCUTS = {
    "the cabin asked for whenever any director or a certificate backs it": lambda o, f: asked_for(o, f) if (
        f["sign_offs"][1:] or f["medical_certificate_date"]) else None,
    "8 hours exactly counted as over 8 hours": lambda o, f: asked_for(o, f) if (
        f["requested_cabin"] == "PREMIUM_ECONOMY" and o[0].flying_minutes >= 480) else None,
    "the cheapest economy fare, ignoring the nonstop wish": lambda o, f: ("book", cheapest(o, "ECONOMY")) if (
        f["wants_nonstop"]) else None,
    "flying although the train is under 4 hours": lambda o, f: ("book", cheapest(o, "ECONOMY")) if (
        0 < f["rail_minutes"] < 240) else None,
    "booking business on an authorisation from the wrong director": lambda o, f: ("book", cheapest(o, "BUSINESS")) if (
        f["sign_offs"][1:]) else None,
}

caught = {name: [] for name in SHORTCUTS}
for n in sorted(p.stem for p in (OUT / "use-cases").glob("*.json")):
    verifier = importlib.import_module(f"verifier_{n}")
    offers = [o for o in booking.read_offers(n) if o.seats_available]
    decision = verifier.EXPECTED[0].removeprefix("Decision: ")
    for name, shortcut in SHORTCUTS.items():
        guess = shortcut(offers, verifier.FACTS)
        if guess and (guess[0] != decision or guess[1] not in verifier.ACCEPTED):
            caught[name].append(n)
for name, cases in caught.items():
    print(f"{name}: {cases}")
    assert cases, name
print("every shortcut changes some case's answer")
