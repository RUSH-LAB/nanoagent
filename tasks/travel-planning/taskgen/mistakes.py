"""Checks that no travel-planning case is degenerate: each plausible mistake, another choosing rule, changes at least
one case's answer. Run from tasks/travel-planning/verifiers."""

import importlib
import inspect
import re
import sys

sys.path.insert(0, ".")
import trip  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ARGS = {case: eval(f"({re.search(r'EXPECTED = expected[(](.*)[)]\n', inspect.getsource(m)).group(1)})")  # noqa: S307
        for case, m in MODULES.items()}
right = trip.plan


def variant(pick_flight=None, in_city=True, choose=None, within=None):
    def plan(destination, budget, flight_id, nights, flights, hotels):
        flight = pick_flight(flights, flight_id) if pick_flight else next(f for f in flights if f[0] == flight_id)
        listed = [h for h in hotels if h[1] == destination] if in_city else hotels
        limit = (budget - flight[1]) / nights
        if choose:
            hotel = choose(listed, limit, budget, nights)
        else:
            hotel = next((h for h in listed if h[2] <= limit), None) or min(listed, key=lambda h: h[2])
        total = flight[1] + hotel[2] * nights
        return flight[0], hotel[0], total, (within or (lambda t, b: t <= b))(total, budget)
    return plan


def mistake(name, plan):
    trip.plan = plan
    try:
        changed = [case for case in CASES if trip.expected(*ARGS[case]) != MODULES[case].EXPECTED]
    finally:
        trip.plan = right
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


results = [
    mistake("the cheapest flight instead of the one asked for",
            variant(pick_flight=lambda flights, wanted: min(flights, key=lambda f: f[1]))),
    mistake("hotels in other cities counted", variant(in_city=False)),
    mistake("the cheapest hotel instead of the first that fits",
            variant(choose=lambda hotels, limit, budget, nights: min(hotels, key=lambda h: h[2]))),
    mistake("the dearest hotel that fits", variant(choose=lambda hotels, limit, budget, nights: max(
        (h for h in hotels if h[2] <= limit), key=lambda h: h[2], default=min(hotels, key=lambda h: h[2])))),
    mistake("the nightly limit from the whole budget", variant(choose=lambda hotels, limit, budget, nights: next(
        (h for h in hotels if h[2] <= budget / nights), min(hotels, key=lambda h: h[2])))),
    mistake("over budget: the first hotel instead of the cheapest", variant(choose=lambda hotels, limit, budget, nights: next(
        (h for h in hotels if h[2] <= limit), hotels[0]))),
    mistake("a total equal to the budget read as over", variant(within=lambda total, budget: total < budget)),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
