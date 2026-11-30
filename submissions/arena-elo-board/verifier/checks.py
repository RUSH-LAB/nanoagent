"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import math

from contract import CASES

# How far a submitted rating may be from the replayed one. The expected score holds a power of 10, so
# ratings are floats that cannot be compared exactly; one battle out of order, or a wrong K, moves a
# rating by far more than this.
TOLERANCE = 1e-6


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def case_problem(case):
    if not 1 <= case <= CASES:
        return f"case must be 1 to {CASES}, not {case}"
    return None


def finite(value):
    return math.isfinite(value)
