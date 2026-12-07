"""Each case's plausible mistakes, applied to its trip or offers: every one must change the case's answer.
Run from tasks/alaska-aam60-flight-policy/verifiers."""

import dataclasses
import importlib
import sys
from datetime import date

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")

import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()

from booking import answers, dated, sign_off  # noqa: E402
from contract import Cabin, Funding, Relation  # noqa: E402


def change(case, trip=None, offers=None):
    v = importlib.import_module(f"verifier_00{case}")
    return answers(trip(v.TRIP) if trip else v.TRIP, offers(v.OFFERS) if offers else v.OFFERS)


def seats_all(offers):
    return [dataclasses.replace(o, seats_available=True) for o in offers]


def relabel_departure(offers, number, new):
    out = []
    for o in offers:
        if o.segments[0].flight_number == number:
            first = dataclasses.replace(o.segments[0], depart_local=o.segments[0].depart_local[:11] + new)
            o = dataclasses.replace(o, segments=[first])
        out.append(o)
    return out


MISTAKES = {
    1: {"Fly America skipped": dict(trip=lambda t: dataclasses.replace(t, funding=Funding.STATE_FUNDS)),
        "sold-out fare booked": dict(offers=seats_all),
        "arrival time skipped": dict(trip=lambda t: dataclasses.replace(t, must_arrive_by=dated("+35d>wed") + " 23:59"))},
    2: {"7:00 counted as before 7": dict(offers=lambda o: relabel_departure(o, "AS 106", "06:59")),
        "deadline skipped": dict(trip=lambda t: dataclasses.replace(t, travel_date=dated("+21d>thu"),
                                                                    must_arrive_by=dated("+21d>thu") + " 23:59"))},
    3: {"calendar month read": dict(trip=lambda t: dataclasses.replace(t, trips_home_taken=[dated("+2m>fri-33d")])),
        "rolling month read": dict(trip=lambda t: dataclasses.replace(t, trips_home_taken=[dated("+2m")]))},
    4: {"Governor's Office skipped": dict(trip=lambda t: dataclasses.replace(
            t, approvals=[*t.approvals, sign_off(Relation.GOVERNORS_OFFICE, dated("-13d>mon+3d"))])),
        "premium honoured": dict(trip=lambda t: dataclasses.replace(t, requested_cabin=Cabin.ECONOMY),
                                 offers=lambda o: [x for x in o if x.cabin != Cabin.ECONOMY])},
    5: {"certificate skipped": dict(trip=lambda t: dataclasses.replace(t, e_certificates=[]))},
}

for case, mistakes in MISTAKES.items():
    right = change(case)
    for name, how in mistakes.items():
        try:
            wrong = change(case, **how)
        except ValueError as error:
            wrong = f"(solver refuses: {error})"
        print(case, name, "SAME!" if wrong == right else "differs", wrong)
