"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re
from decimal import ROUND_HALF_EVEN, Decimal

DATE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
MAX_DAYS = 20
CENT = Decimal("0.01")


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def window_problem(value):
    """``value``: a contract ChangesInput or DropsInput."""
    if not DATE.fullmatch(value.as_of):
        return f"as_of {value.as_of!r} is not a date, YYYY-MM-DD"
    if not 1 <= value.days <= MAX_DAYS:
        return f"days must be between 1 and {MAX_DAYS}"
    return None


def echo_problem(input_value, output_value):
    """What of the window the output does not give back as given, or None."""
    if output_value.as_of != input_value.as_of or output_value.days != input_value.days:
        return "as_of or days is not the window asked for"
    return None


def change_percent(start_close, end_close):
    """The change from ``start_close`` to ``end_close`` in percent, to 2 decimals, as the tools compute it."""
    first, last = Decimal(repr(start_close)), Decimal(repr(end_close))
    return float(((last / first - 1) * 100).quantize(CENT, ROUND_HALF_EVEN))


def changes_problem(changes, as_of):
    """What is wrong with a list of contract PriceChanges over a window ending ``as_of``, or None."""
    symbols = [change.symbol for change in changes]
    if len(set(symbols)) != len(symbols):
        return "a stock is listed twice"
    for change in changes:
        if not change.symbol or not change.name:
            return "a stock has no symbol or name"
        if not DATE.fullmatch(change.start_date) or change.start_date >= as_of:
            return f"{change.symbol}'s start_date {change.start_date!r} is not a date before as_of"
        if change.start_close <= 0 or change.end_close <= 0:
            return f"{change.symbol} has a close that is not a price"
        if change.change_percent != change_percent(change.start_close, change.end_close):
            return f"{change.symbol}'s change_percent is not the change between its closes"
    return None


def drops_problem(output_value):
    """What is wrong with a contract DropsOutput's drops, or None."""
    problem = changes_problem(output_value.drops, output_value.as_of)
    if problem:
        return problem
    for change in output_value.drops:
        if change.change_percent > -output_value.min_drop_percent:
            return f"{change.symbol} fell {-change.change_percent}%, less than {output_value.min_drop_percent}%"
    order = [(change.change_percent, change.symbol) for change in output_value.drops]
    if order != sorted(order):
        return "drops are not largest first, ties by symbol"
    return None
