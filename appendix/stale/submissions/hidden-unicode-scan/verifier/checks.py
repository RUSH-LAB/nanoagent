"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re

from contract import CASES

# U+ and upper-case hex: 4 digits, or 5 to 6 without a leading zero.
CODEPOINT = re.compile(r"U\+(?:[0-9A-F]{4}|[1-9A-F][0-9A-F]{4,5})")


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


def lines_problem(lines):
    if not lines:
        return "the document has no line"
    for number, line in enumerate(lines, start=1):
        if "\n" in line:
            return f"line {number} holds a newline"
    return None


def written(char):
    """A character's code point as the task writes it."""
    return f"U+{ord(char):04X}"
