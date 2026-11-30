from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    REPAIR_TRACE = "repair_trace"


class Task(Enum):
    REPAIR_PROTOCOL_TRACE = "repair-protocol-trace"


class RepairKind(Enum):
    NONE = "none"
    DELETE = "delete"
    INSERT = "insert"
    REPLACE = "replace"
    UNREPAIRABLE = "unrepairable"


@dataclass
class Transition(Output):
    source: Annotated[str, "Source state"]
    event: Annotated[str, "Non-empty event name"]
    target: Annotated[str, "Target state"]


@dataclass
class RepairInput(Output):
    states: Annotated[list[str], "Two to eight unique states"]
    initial: Annotated[str, "Initial state"]
    accepting: Annotated[list[str], "One or more accepting states"]
    transitions: Annotated[list[Transition], "Deterministic transitions, unique by source and event"]
    trace: Annotated[list[str], "At most twelve observed events"]


@dataclass
class RepairOutput(Output):
    kind: Annotated[RepairKind, "Canonical repair kind or unrepairable"]
    index: Annotated[int, "Edited zero-based position; -1 for none or unrepairable"]
    event: Annotated[str, "Inserted or replacement event; empty otherwise"]
    repaired_trace: Annotated[list[str], "Accepted repaired trace, or empty when unrepairable"]
    final_state: Annotated[str, "Final accepting state, or empty when unrepairable"]


TOOLS = {Tool.REPAIR_TRACE: (RepairInput, RepairOutput)}
TASKS = {Task.REPAIR_PROTOCOL_TRACE: (RepairInput, RepairOutput)}
