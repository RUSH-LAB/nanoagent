"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


COURSE = "A course code exactly as the catalog writes it, e.g. COMP 382"


REQUIREMENT = "A requirement's id exactly as the catalog gives it, e.g. theory"


@dataclass
class RequirementResult(Output):
    requirement: Annotated[str, REQUIREMENT]
    satisfied: Annotated[bool, "true when the courses applied here meet the requirement"]
    courses: Annotated[list[Annotated[str, COURSE]], "The courses applied to this requirement, each used by no other requirement"]
    missing: Annotated[
        int,
        "What is still needed with these courses: all and choose, how many more courses; credits, how many more "
        "credits; 0 when satisfied",
    ]


@dataclass
class AuditOutput(Output):
    requirements: Annotated[list[RequirementResult], "One result per requirement of the catalog, in the catalog's order"]
    total_credits: Annotated[int, "The credits of every course passed, each course counted once"]
    graduation_ready: Annotated[bool, "true when every requirement is satisfied and total_credits reaches the program's total"]
