"""Checks that no vumc-flight-policy case is degenerate: each plausible mistake, an edit to the student's rules.py,
changes at least one case's answer. Where the student's rules refuse the path a mistake takes, the edit also lifts
that refusal, so the mistake gives an answer. Run from tasks/vumc-flight-policy/verifiers. The cases' dates move with
the run, so this checks them as a run today would give them."""

import datetime
import importlib
import sys
import types
from pathlib import Path

sys.path[:0] = [".", "../../../benchmark"]
import rundate  # noqa: E402

rundate.today = datetime.date.today()
import booking  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
SOURCE = Path("rules.py").read_text(encoding="utf-8")
MODULES = {case: Path(f"verifier_{case}.py").read_text(encoding="utf-8") for case in CASES}
LIFT_WISH = ('            raise ValueError("an airline wish that the lowest fare already meets is not modelled")',
             "            pass")
LIFT_US_LOWEST = ('            raise ValueError("Fly America where a U.S. carrier is already the lowest fare is not modelled")',
                  "            pass")

EDITS = {
    "four hours read as four hours or more": [('        return any(minutes > limit for minutes in out + back)',
                                               '        return any(minutes >= limit for minutes in out + back)')],
    "an approval subject to the policy taken as unconditional": [
        ("    met = [offer for offer in premium if verdicts[offer.offer_id] is True]", "    met = premium")],
    "the officer's approval ignored: economy on a long flight": [
        ("    officer = signed(trip, SignOffSubject.PREMIUM_CABIN, [Approver.OFFICER])", "    officer = []")],
    "Fly America ignored": [("    fly_america = trip.funding == Funding.FEDERAL_AWARD and international",
                             "    fly_america = False"), LIFT_WISH],
    "Open Skies accepted on a Defense award": [
        ("        pool = [offer for offer in usable if offer.carrier in US_CARRIERS]",
         "        pool = [offer for offer in usable if offer.carrier in US_CARRIERS or offer.carrier == trip.preferred_airline]"),
        ('            raise ValueError("Fly America with only one kind of carrier on the route is not modelled")',
         "            pass"), LIFT_US_LOWEST],
    "booked without the supervisor's approval of the trip": [("    if not trips:", "    if False:")],
    "the latest arrival ignored": [("    if trip.must_arrive_by:", "    if False:")],
}


def run(source):
    module = types.ModuleType("rules")
    exec(compile(source, "rules.py", "exec"), module.__dict__)  # noqa: S102
    booking.solve = module.solve
    changed = []
    for case in CASES:
        namespace = {}
        try:
            exec(compile(MODULES[case], f"verifier_{case}.py", "exec"), namespace)  # noqa: S102
        except ValueError:
            continue  # the student's rules refuse the edited path: not counted as a change
        if namespace["EXPECTED"] != RIGHT[case]:
            changed.append(case)
    return changed


results = []
for name, edits in EDITS.items():
    source = SOURCE
    for old, new in edits:
        if source.count(old) != 1:
            raise SystemExit(f"{name}: {old!r} is not in rules.py exactly once")
        source = source.replace(old, new)
    changed = run(source)
    print(f"{name}: changes {changed or 'NOTHING'}")
    results.append(bool(changed))
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
