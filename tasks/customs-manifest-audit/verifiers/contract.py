"""The one type of the student's contract.py that the solver uses, copied unchanged."""

from enum import Enum


class Violation(Enum):
    WRONG_HS = "WRONG_HS"
    MISSING_LICENSE = "MISSING_LICENSE"
    UNDERVALUED = "UNDERVALUED"
    EMBARGOED_ORIGIN = "EMBARGOED_ORIGIN"
