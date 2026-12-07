"""Checks that no uc-g28-flight-policy case is degenerate: each plausible mistake, an edit to the student's rules.py,
changes at least one case's answer. Run from tasks/uc-g28-flight-policy/verifiers."""

import importlib
import sys
import types
from pathlib import Path

sys.path.insert(0, ".")
import booking  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
SOURCE = Path("rules.py").read_text(encoding="utf-8")
MODULES = {case: Path(f"verifier_{case}.py").read_text(encoding="utf-8") for case in CASES}

EDITS = {
    "Fly America ignored: the cheapest fare on a federal award": [
        ("    if federal:\n        allowed, reasons, note = fly_america(economy)", "    if False:\n        allowed, reasons, note = fly_america(economy)")],
    "a foreign carrier allowed whenever no U.S. carrier flies nonstop": [
        ("    if extension >= EXTENSION_MINUTES:  # line 614, inclusive", "    if True:")],
    "business never booked for being cheaper than coach": [
        ("    if low_premium.fare_cents < low_economy.fare_cents:", "    if False:")],
    "the red-eye before a same-morning start not counted": [
        ("    night = overnight_no_rest(trip, low_premium)", "    night = False")],
    "the unused ticket ignored": [("    if trip.unused_tickets:", "    if False:")],
    "a dean's sign-off taken as the Chancellor's": [
        ("        elif entry.signer_role == SignerRole.CHANCELLOR:", "        elif True:")],
    "a sign-off without written delegation declined to coach instead of held": [
        ("    if pending:\n", "    if pending:\n        refused = [ReasonCode.APPROVER_NOT_AUTHORIZED]\n    if False:\n")],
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
