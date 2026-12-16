"""The student's contract types that planner.py uses, as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class Node:
    id: str
    dependencies: list[str]
    input_fields: list[str]
    cached: bool


@dataclass
class RecheckInput:
    nodes: list[Node]
    changed_fields: list[str]


@dataclass
class RecheckOutput:
    rerun_ids: list[str]
    reused_ids: list[str]
    execution_order: list[str]
