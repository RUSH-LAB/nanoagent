"""Verdict helpers shared by every module: a result, a named check, a verdict built from checks, and
how a number is shown in a message. Pure functions of their arguments."""

import math
from decimal import Decimal
from fractions import Fraction

SHOWN_PLACES = 6


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def check(identifier, ok, expected=None, actual=None, message=""):
    """One named check: ok is True (holds), False (fails) or None (not checked, because a check it
    needs failed); message says why it fails or why it was not checked, and is "" when it holds."""
    return {"id": identifier, "ok": ok, "expected": expected, "actual": actual, "message": "" if ok else message}


def summary(checks):
    """The first failing check (else the first not checked) and why, then how many more fail."""
    failed = [entry for entry in checks if entry["ok"] is False]
    first = failed[0] if failed else next(entry for entry in checks if entry["ok"] is not True)
    more = f" (+{len(failed) - 1} more)" if len(failed) > 1 else ""
    return f"{first['id']}: {first['message']}{more}"


def finite(number):
    """``number`` as an exact Fraction (a float's exact binary value), or None for NaN or infinity."""
    if isinstance(number, bool) or not isinstance(number, int | float):
        return None
    if isinstance(number, float) and not math.isfinite(number):
        return None
    return Fraction(number)


def written(number):
    """A JSON number as the decimal it is written as (its shortest repr): 0.1 is 1/10. None for NaN or infinity."""
    if finite(number) is None:
        return None
    return Fraction(repr(number))


def shown(value):
    """An exact amount for a message: its decimal when that ends within 6 places, else about 6 places."""
    if value is None:
        return "none"
    if not isinstance(value, Fraction):
        return repr(value)
    scaled = value * 10**SHOWN_PLACES
    rounded = math.floor(scaled + Fraction(1, 2))
    text = f"{Decimal(rounded).scaleb(-SHOWN_PLACES):f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return ("" if scaled == rounded else "about ") + text


def plain(value):
    """A number fit for a verdict's JSON: a whole Fraction as int, another as float, NaN and infinity as text."""
    if isinstance(value, Fraction):
        return int(value) if value.denominator == 1 else float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    return value
