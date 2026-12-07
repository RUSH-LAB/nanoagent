"""Writes zl166-protocol-trace-repairer's five cases (XState machines, events exports, use cases, verifiers) and
prints each answer with every accepted one-change repair. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/zl166-protocol-trace-repairer")
sys.path.insert(0, str(TASK / "verifiers"))
from repair import RepairInput, answer, events_export, run, stated, xstate  # noqa: E402


def machine_json(machine_id, initial, states):
    """An XState machine config: states maps a name to its `on` map, or to None for a final state."""
    body = {"id": machine_id, "initial": initial, "states": {}}
    for name, on in states.items():
        body["states"][name] = {"type": "final"} if on is None else {"on": on}
    return json.dumps(body, indent=2) + "\n"


def export(column, rows):
    """An events export: (record, event, occurred_at), written in the table's row order."""
    return "\n".join([f"event_id,{column},event,occurred_at"] +
                     [f"{9000 + i},{r},{e},{t}" for i, (r, e, t) in enumerate(rows)]) + "\n"


CASES = {
    "001": dict(
        what="the missing ship event, inserted before deliver",
        stated=("created", ["delivered", "cancelled"],
                [("created", "pay", "paid"), ("created", "cancel", "cancelled"), ("paid", "ship", "shipped"),
                 ("paid", "refund", "cancelled"), ("shipped", "deliver", "delivered")]),
        trace=["pay", "deliver"],
        prompt="Our order checker rejected order 5521 and I can't see why. Orders start as created. From created, "
               "pay moves it to paid and cancel to cancelled. From paid, ship moves it to shipped and refund to "
               "cancelled. From shipped, deliver moves it to delivered. An order is finished when it's delivered or "
               "cancelled. Order 5521's events were pay, then deliver. What's the one change that would make it "
               "valid?"),
    "002": dict(
        what="a doubled REPLY: deleting either copy works, and the earlier one is the fix",
        machine=("ticket.machine.json", machine_json("ticket", "new", {
            "new": {"ASSIGN": "open"}, "open": {"REPLY": "pending", "RESOLVE": "resolved"},
            "pending": {"CUSTOMER_REPLY": "open"}, "resolved": {"CLOSE": "closed", "REOPEN": "open"},
            "closed": None})),
        trace=["ASSIGN", "REPLY", "REPLY", "CUSTOMER_REPLY", "RESOLVE", "CLOSE"],
        prompt="Ticket 30418 fails our lifecycle check. Its history is ASSIGN, REPLY, REPLY, CUSTOMER_REPLY, RESOLVE, "
               "CLOSE. I've attached the ticket state machine from our repo. Which single change to the history "
               "fixes it?"),
    "003": dict(
        what="a missing approval: approve and auto_approve both work, and approve comes first",
        machine=("expense.machine.json", machine_json("expense", "draft", {
            "draft": {"submit": "submitted"},
            "submitted": {"approve": "approved", "auto_approve": "approved", "reject": "draft"},
            "approved": {"pay": "paid"}, "paid": None})),
        export=("events.csv", "report_id", "ER-2207", [
            ("ER-2201", "submit", "2026-11-02T09:14:00Z"), ("ER-2207", "submit", "2026-11-03T10:02:00Z"),
            ("ER-2201", "auto_approve", "2026-11-03T10:30:00Z"), ("ER-2207", "reject", "2026-11-04T16:45:00Z"),
            ("ER-2201", "pay", "2026-11-05T08:00:00Z"), ("ER-2207", "submit", "2026-11-05T11:20:00Z"),
            ("ER-2210", "submit", "2026-11-06T13:05:00Z"), ("ER-2207", "pay", "2026-11-07T08:00:00Z"),
            ("ER-2210", "approve", "2026-11-07T09:40:00Z")]),
        prompt="Finance flagged expense report ER-2207 as paid without a valid history. I've attached our expense "
               "state machine and this week's events export. What one change would make ER-2207's history valid?"),
    "004": dict(
        what="the history is already valid",
        stated=("trial", ["cancelled", "expired"],
                [("trial", "convert", "active"), ("trial", "expire", "expired"), ("active", "pause", "paused"),
                 ("paused", "resume", "active"), ("active", "cancel", "cancelled")]),
        trace=["convert", "pause", "resume", "cancel"],
        prompt="quick sanity check. subscriptions start in trial. trial goes to active on convert or to expired on "
               "expire, active goes to paused on pause or cancelled on cancel, and paused goes back to active on "
               "resume. cancelled and expired are the end states. one customer's events were convert, pause, resume, "
               "cancel. my colleague thinks something's missing, what needs fixing?"),
    "005": dict(
        what="two problems, so no single change fixes it",
        machine=("shipment.machine.json", machine_json("shipment", "label_created", {
            "label_created": {"PICKUP": "in_transit"},
            "in_transit": {"ARRIVE": "at_hub", "OUT_FOR_DELIVERY": "out_for_delivery"},
            "at_hub": {"DEPART": "in_transit"},
            "out_for_delivery": {"DELIVER": "delivered", "FAIL_ATTEMPT": "at_hub"},
            "delivered": None})),
        export=("tracking_events.csv", "tracking_no", "1Z88A41", [
            ("1Z88A40", "PICKUP", "2026-11-28T07:10:00Z"), ("1Z88A41", "PICKUP", "2026-11-28T07:42:00Z"),
            ("1Z88A41", "DEPART", "2026-11-28T15:05:00Z"), ("1Z88A40", "ARRIVE", "2026-11-28T18:30:00Z"),
            ("1Z88A41", "ARRIVE", "2026-11-29T04:12:00Z"), ("1Z88A40", "DEPART", "2026-11-29T05:00:00Z"),
            ("1Z88A41", "DELIVER", "2026-11-29T13:48:00Z")]),
        prompt="Can you look at parcel 1Z88A41? The carrier's tracking events export and our shipment state machine "
               "are attached. Its history doesn't pass validation. What's the one event we'd need to fix?"),
}
VERIFIER = '''"""Use case {case} of zl166-protocol-trace-repairer: {what}."""

from repair import answer, check_answer, {imports}

{machine_comment}
MACHINE = {machine}
{trace_comment}
TRACE = {trace}
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, spec in CASES.items():
    folder = TASK / "use-cases" / "files" / case
    files = {}
    imports = []
    if "machine" in spec:
        folder.mkdir(parents=True, exist_ok=True)
        name, text = spec["machine"]
        (folder / name).write_text(text, encoding="utf-8")
        files[name] = f"use-cases/files/{case}/{name}"
        machine_src, machine_comment = f'xstate("{case}", "{name}")', "# The state machine, the XState file the prompt attaches."
        machine = xstate(case, name)
        imports.append("xstate")
    else:
        machine_src = "stated(" + json.dumps(spec["stated"][0]) + ", " + json.dumps(spec["stated"][1]) + ", " + \
            json.dumps([list(t) for t in spec["stated"][2]]) + ")"
        machine_comment = "# The state machine as the prompt states it: initial state, end states, (from, event, to)."
        machine = stated(*spec["stated"])
        imports.append("stated")
    if "export" in spec:
        name, column, record, rows = spec["export"]
        (folder / name).write_text(export(column, rows), encoding="utf-8")
        files[name] = f"use-cases/files/{case}/{name}"
        trace_src, trace_comment = f'events_export("{case}", "{name}", "{column}", "{record}")', \
            f"# {record}'s events, from the export the prompt attaches."
        trace = events_export(case, name, column, record)
        imports.append("events_export")
    else:
        trace_src, trace_comment = json.dumps(spec["trace"]), "# The history as the prompt states it."
        trace = spec["trace"]
    body = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{case}.py", **({"files": files} if files else {})}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, what=spec["what"], imports=", ".join(sorted(imports)), machine_comment=machine_comment,
        machine=machine_src, trace_comment=trace_comment, trace=trace_src), encoding="utf-8")
    print(case, trace, answer(machine, trace))
    value = RepairInput(*machine[:3], machine[3], trace)
    events = sorted({t.event for t in machine[3]})
    accepted = [("delete", i) for i in range(len(trace)) if run(value, trace[:i] + trace[i + 1:])]
    accepted += [("insert", i, e) for i in range(len(trace) + 1) for e in events if run(value, trace[:i] + [e] + trace[i:])]
    accepted += [("replace", i, e) for i in range(len(trace)) for e in events
                 if e != trace[i] and run(value, trace[:i] + [e] + trace[i + 1:])]
    print("    every repair:", accepted)
