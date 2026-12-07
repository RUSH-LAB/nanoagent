"""The types of the student's contract.py that doctor.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


class DeadlockStatus(Enum):
    NO_DEADLOCK = "no_deadlock"
    RECOVERY_PLAN = "recovery_plan"
    UNRECOVERABLE = "unrecoverable_under_model"


@dataclass
class ThreadState:
    id: str
    held_locks: list[str]
    waiting_for: str | None
    can_abort: bool
    rollback_cost: int


@dataclass
class DeadlockInput:
    locks: list[str]
    threads: list[ThreadState]


@dataclass
class WaitForEdge:
    waiter: str
    holder: str
    lock: str


@dataclass
class DeadlockCycle:
    members: list[str]


@dataclass
class RecoveryPlan:
    victims: list[str]
    released_locks: list[str]
    remaining_edges: list[WaitForEdge]


@dataclass
class DeadlockOutput:
    snapshot: DeadlockInput
    status: DeadlockStatus
    wait_for_edges: list[WaitForEdge]
    cycles: list[DeadlockCycle]
    cycle_members: list[str]
    blocked_behind_cycles: list[str]
    plan: RecoveryPlan | None
    total_rollback_cost: int | None
    explanation: str
