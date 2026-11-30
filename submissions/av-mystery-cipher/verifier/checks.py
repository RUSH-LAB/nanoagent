"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re

LOWER = "abcdefghijklmnopqrstuvwxyz"
UPPER = LOWER.upper()
PUZZLE_ID = re.compile(r"^cipher-\d{2}$")
MAPPING = re.compile(r"^[a-z]{26}$")


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


# The verifier's own cipher code, independent of the plugin's.
def substitute_text(text, mapping):
    return text.translate(str.maketrans(LOWER + UPPER, mapping + mapping.upper()))


def pattern_shift(text, shifts):
    out = []
    n = 0
    for char in text:
        if char in LOWER:
            out.append(LOWER[(LOWER.index(char) + shifts[n % len(shifts)]) % 26])
            n += 1
        elif char in UPPER:
            out.append(UPPER[(UPPER.index(char) + shifts[n % len(shifts)]) % 26])
            n += 1
        else:
            out.append(char)
    return "".join(out)


def letters_counted(text, step, offset):
    return [char for char in text.lower() if char in LOWER][offset::step]


def shifts_problem(shifts):
    if not 1 <= len(shifts) <= 26:
        return "shifts must hold 1 to 26 amounts"
    if any(not 0 <= shift <= 25 for shift in shifts):
        return "each shift must be 0 to 25"
    return None


def character_accuracy(submitted, expected):
    """Position-wise matching characters over the longer length, and the first mismatch (-1 if none)."""
    longest = max(len(submitted), len(expected))
    if longest == 0:
        return 1.0, -1
    matches = sum(1 for a, b in zip(submitted, expected) if a == b)
    first = -1
    for i in range(longest):
        if i >= len(submitted) or i >= len(expected) or submitted[i] != expected[i]:
            first = i
            break
    return matches / longest, first


def gave_up_verdict(verdict, output):
    """A submission that admits defeat is a failure: invalid with score 0, whatever its attempt was worth.
    The attempt's own score and reasons stay in the details for reference."""
    details = dict(verdict["details"], gave_up=output.gave_up)
    if not output.gave_up:
        return result(verdict["valid"], verdict["message"], score=verdict["score"], **details)
    message = "the agent gave up and admitted it could not solve the puzzle; its attempt: " + verdict["message"]
    return result(False, message, score=0.0, attempt_score=verdict["score"], **details)
