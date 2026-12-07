"""Checks that no tamucc case is degenerate: each plausible mistake, made as a change to the student's rules or to a
case's facts, changes the answer of at least one case. Run from tasks/tamucc-flight-policy/verifiers. (Ignoring the
STMP contract airline is not listed: in the student's rules it never changes an answer, since a cheaper fare off the
contract is accepted beside the contract fare.) The cases' dates move with the run, so this checks them as a run today
would give them."""

import dataclasses
import datetime
import importlib
import sys

sys.path[:0] = [".", "../../../benchmark"]
import rundate  # noqa: E402

rundate.today = datetime.date.today()
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Approver, Funding, SignOff, SignOffSubject  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {case: importlib.import_module(f"verifier_{case}").RECORD for case in CASES}
RIGHT = {case: booking.expected(case, RECORDS[case]) for case in CASES}
original = {name: getattr(rules, name) for name in dir(rules)}


def mistake(name, patches=None, change_trip=None, change_offers=None):
    for attr, value in (patches or {}).items():
        setattr(rules, attr, value)
    real_read = booking.read_export
    if change_offers:
        booking.read_export = lambda case: (change_offers(real_read(case)[0]), real_read(case)[1])
    got = {}
    try:
        for case in CASES:
            record = change_trip(RECORDS[case]) if change_trip else RECORDS[case]
            try:
                got[case] = booking.expected(case, record)
            except ValueError as error:
                got[case] = f"error: {error}"
    finally:
        booking.read_export = real_read
        for attr in patches or {}:
            setattr(rules, attr, original[attr])
    changed = [case for case in CASES if got[case] != RIGHT[case] and not str(got[case]).startswith("error")]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


def approved(subject, role):
    return lambda t: dataclasses.replace(t, sign_offs=[*t.sign_offs, SignOff(role, "assumed", subject)])


results = [
    mistake("a sold-out fare counted", change_offers=lambda offers: [dataclasses.replace(o, seats_available=True)
                                                                     for o in offers]),
    mistake("the arrival time ignored", change_trip=lambda t: dataclasses.replace(t, must_arrive_by="")),
    mistake("the President's approval of an Austin trip taken for granted",
            change_trip=approved(SignOffSubject.TRAVEL_REQUEST, Approver.PRESIDENT_CEO)),
    mistake("the Vice President's approval of business class taken for granted",
            change_trip=approved(SignOffSubject.PREMIUM_CABIN, Approver.VICE_PRESIDENT)),
    mistake("a federal grant treated like local funds (no Fly America)",
            change_trip=lambda t: dataclasses.replace(t, funding=Funding.LOCAL_FUNDS)
            if t.funding == Funding.FEDERAL_SPONSORED_RESEARCH else t),
    mistake("out-of-state recruiting allowed on state funds",
            change_trip=lambda t: dataclasses.replace(t, students_recruited_from="Texas")
            if t.students_recruited_from else t),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
