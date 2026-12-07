"""The student's contract types that scoring.py uses, as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class StudentAnswer:
    student_id: str
    text: str


@dataclass
class PhraseAlternative:
    all_of: list[str]
    none_of: list[str]


@dataclass
class EvidenceGroup:
    alternatives: list[PhraseAlternative]


@dataclass
class Grade:
    student_id: str
    score: float
