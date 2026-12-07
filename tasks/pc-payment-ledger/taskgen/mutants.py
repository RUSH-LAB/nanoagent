"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/pc-payment-ledger/verifiers && python3 ../taskgen/mutants.py
"""

import dataclasses
import datetime
import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = datetime.date.today()  # the relative cases' dates move with the run: any date gives the same answers
import ledger  # noqa: E402
from contract import EventKind  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}
TODAY = {n: None if n == "004" else rundate.today for n in CASES}
ORIGINAL = ledger.reconcile_ledger


def renumbered(value, workspace):
    """Every row counted, an ERA received twice included."""
    events = [dataclasses.replace(e, event_id=f"{e.event_id}-{i}") for i, e in enumerate(value.events)]
    ids = {e.event_id: e.event_id for e in events}
    for e in events:
        if e.reverses_id:
            e.reverses_id = next(x for x in ids if x.startswith(e.reverses_id + "-"))
    return ORIGINAL(dataclasses.replace(value, events=events), workspace)


def no_reversals(value, workspace):
    return ORIGINAL(dataclasses.replace(value, events=[e for e in value.events if e.kind != EventKind.REVERSAL]), workspace)


def no_cutoff(value, workspace):
    return ORIGINAL(dataclasses.replace(value, as_of="2099-12-31"), workspace)


def exclusive(value, workspace):
    day = datetime.date.fromisoformat(value.as_of) - datetime.timedelta(days=1)
    return ORIGINAL(dataclasses.replace(value, as_of=day.isoformat()), workspace)


def by_amount(value, workspace):
    """Two payments of the same amount on a claim taken for one received twice."""
    seen, events = set(), []
    for e in value.events:
        if (e.claim_id, e.kind, e.amount_cents) not in seen or e.kind == EventKind.REVERSAL:
            events.append(e)
        seen.add((e.claim_id, e.kind, e.amount_cents))
    return ORIGINAL(dataclasses.replace(value, events=events), workspace)


failed = False
for name, new in (("every row counted, duplicates too", renumbered), ("reversals ignored", no_reversals),
                  ("postings after the close counted", no_cutoff), ("the close date itself left out", exclusive),
                  ("same-amount payments taken as duplicates", by_amount)):
    with mock.patch.object(ledger, "reconcile_ledger", new):
        wrong = [n for n in CASES if ledger.expected(n, V[n].CLOSE, TODAY[n]) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
wrong = [n for n in CASES if [line.replace("balance -", "balance ") for line in V[n].EXPECTED] != V[n].EXPECTED]
print(f"the balance's sign dropped: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
