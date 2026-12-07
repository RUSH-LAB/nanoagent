"""The student's contract.py types that rules.expected reads (Candidate, DataOutput), as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class Candidate:
    id: str
    cost: int
    value: int
    targets: list[str]
    verified: bool


@dataclass
class DataOutput:
    budget: int
    max_sources: int
    required_targets: list[str]
    candidates: list[Candidate]
