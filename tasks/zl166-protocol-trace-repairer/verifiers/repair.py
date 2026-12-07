"""What every zl166-protocol-trace-repairer verifier shares: the state machine (as the prompt states it, or the case's
XState machine JSON) and the event history (as the prompt states it, or the case's events export) read into the
student's RepairInput, the student's repair (src/plugin/repair.py: repair_trace, copied below with the contract types
it reads), and the reply's lines checked."""

import csv
import json
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


class RepairKind(Enum):
    NONE = "none"
    DELETE = "delete"
    INSERT = "insert"
    REPLACE = "replace"
    UNREPAIRABLE = "unrepairable"


@dataclass
class Transition:
    source: str
    event: str
    target: str


@dataclass
class RepairInput:
    states: list
    initial: str
    accepting: list
    transitions: list
    trace: list


@dataclass
class RepairOutput:
    kind: RepairKind
    index: int
    event: str
    repaired_trace: list
    final_state: str


ORDER = {RepairKind.DELETE: 0, RepairKind.INSERT: 1, RepairKind.REPLACE: 2}


def validate(value):
    states = set(value.states)
    if (
        not 2 <= len(value.states) <= 8
        or len(states) != len(value.states)
        or value.initial not in states
        or not value.accepting
        or not set(value.accepting) <= states
    ):
        raise ValueError("invalid states")
    keys = [(item.source, item.event) for item in value.transitions]
    if len(keys) != len(set(keys)) or any(
        item.source not in states or item.target not in states or not item.event for item in value.transitions
    ):
        raise ValueError("transitions must be deterministic and reference known states")
    if len(value.trace) > 12:
        raise ValueError("trace is too long")


def run(value, trace):
    table = {(item.source, item.event): item.target for item in value.transitions}
    state = value.initial
    for event in trace:
        if (state, event) not in table:
            return ""
        state = table[(state, event)]
    return state if state in value.accepting else ""


def repair_trace(value, workspace):
    validate(value)
    final = run(value, value.trace)
    if final:
        return RepairOutput(kind=RepairKind.NONE, index=-1, event="", repaired_trace=value.trace, final_state=final)
    events = sorted({item.event for item in value.transitions})
    choices = []
    for index in range(len(value.trace)):
        candidate = value.trace[:index] + value.trace[index + 1 :]
        final = run(value, candidate)
        if final:
            choices.append((index, ORDER[RepairKind.DELETE], "", RepairKind.DELETE, candidate, final))
    for index in range(len(value.trace) + 1):
        for event in events:
            candidate = value.trace[:index] + [event] + value.trace[index:]
            final = run(value, candidate)
            if final:
                choices.append((index, ORDER[RepairKind.INSERT], event, RepairKind.INSERT, candidate, final))
    for index in range(len(value.trace)):
        for event in events:
            if event == value.trace[index]:
                continue
            candidate = value.trace[:index] + [event] + value.trace[index + 1 :]
            final = run(value, candidate)
            if final:
                choices.append((index, ORDER[RepairKind.REPLACE], event, RepairKind.REPLACE, candidate, final))
    if not choices:
        return RepairOutput(kind=RepairKind.UNREPAIRABLE, index=-1, event="", repaired_trace=[], final_state="")
    index, _, event, kind, candidate, final = min(choices)
    return RepairOutput(kind=kind, index=index, event=event, repaired_trace=candidate, final_state=final)


def stated(initial, accepting, transitions):
    """The machine as the prompt states it: transitions as (from, event, to)."""
    states = list(dict.fromkeys([initial, *accepting, *(s for t in transitions for s in (t[0], t[2]))]))
    return states, initial, list(accepting), [Transition(*t) for t in transitions]


def xstate(case, name):
    """The machine of an XState machine JSON: `initial`, and per state its `on` map of event to target (a string
    or {"target": ...}); a state with `"type": "final"` accepts."""
    config = json.loads((FILES / case / name).read_text(encoding="utf-8"))
    transitions, accepting = [], []
    for state, body in config["states"].items():
        if body.get("type") == "final":
            accepting.append(state)
        for event, target in body.get("on", {}).items():
            transitions.append(Transition(state, event, target["target"] if isinstance(target, dict) else target))
    return list(config["states"]), config["initial"], accepting, transitions


def events_export(case, name, record_column, record):
    """The events of one record from an events export, in the order of its `occurred_at` column."""
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row[record_column] == record]
    return [row["event"] for row in sorted(rows, key=lambda row: row["occurred_at"])]


def answer(machine, trace):
    states, initial, accepting, transitions = machine
    out = repair_trace(RepairInput(states, initial, accepting, transitions, list(trace)), None)
    if out.kind is RepairKind.UNREPAIRABLE:
        return ["Fix: not possible with one change"]
    if out.kind is RepairKind.NONE:
        return ["Fix: none", f"Ends in: {out.final_state}"]
    lines = [f"Fix: {out.kind.value}", f"Position: {out.index + 1}"]
    if out.kind is not RepairKind.DELETE:
        lines.append(f"Event: {out.event}")
    return lines + [f"Ends in: {out.final_state}"]


def check_answer(run_folder, expected):
    entries = json.loads((Path(run_folder) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every line is right"}
