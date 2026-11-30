import re
from decimal import Decimal, DecimalException

from contract import AuditStatus, BridgeIssue

from .checks import result
from .fixtures import FIELDS, bridge

MAX_DECIMAL_CHARACTERS = 64
MAX_ABSOLUTE_AMOUNT = Decimal("1e18")
MIN_DECIMAL_EXPONENT = -18
MAX_DECIMAL_EXPONENT = 18
DECIMAL_PATTERN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def bounded_decimal(text):
    if not 1 <= len(text) <= MAX_DECIMAL_CHARACTERS or DECIMAL_PATTERN.fullmatch(text) is None:
        return None
    try:
        number = Decimal(text)
        if not number.is_finite():
            return None
        exponent = number.as_tuple().exponent
        if exponent < MIN_DECIMAL_EXPONENT or exponent > MAX_DECIMAL_EXPONENT:
            return None
        if abs(number) > MAX_ABSOLUTE_AMOUNT:
            return None
    except DecimalException:
        return None
    return number


def proposed(arguments):
    return {
        FIELDS[0]: arguments.opening_cash,
        FIELDS[1]: arguments.operating,
        FIELDS[2]: arguments.investing,
        FIELDS[3]: arguments.financing,
        FIELDS[4]: arguments.fx_effect,
        FIELDS[5]: arguments.closing_cash,
    }


def expected(arguments):
    rows = bridge(arguments.company, arguments.fiscal_year)
    if len(rows) != len(FIELDS):
        return None
    given = proposed(arguments)
    numbers = {field: bounded_decimal(value) for field, value in given.items()}
    if any(number is None for number in numbers.values()):
        return False
    authoritative = {row["field"]: row for row in rows}
    issues = [
        BridgeIssue(field, given[field], authoritative[field]["value"], authoritative[field]["source_id"])
        for field in FIELDS
        if numbers[field] != Decimal(authoritative[field]["value"])
    ]
    residual = numbers[FIELDS[5]] - sum((numbers[field] for field in FIELDS[:5]), Decimal(0))
    status = AuditStatus.MISMATCHES_FOUND if issues else AuditStatus.NO_MISMATCHES
    return (status, issues, authoritative[FIELDS[5]]["value"], format(residual, "f"))


def verify_task(arguments, output, reference, workspace):
    wanted = expected(arguments)
    if wanted is None:
        return result(False, "company and fiscal_year must identify one complete fixture bridge")
    if wanted is False:
        return result(
            False,
            "every proposed amount must be a finite ASCII decimal of at most 64 characters, decimal exponent "
            "from -18 through 18, and absolute value at most 1e18",
        )
    if output is None:
        return result(False, "missing task submission")
    valid = (output.status, output.issues, output.corrected_closing_cash, output.proposed_residual) == wanted
    return result(
        valid,
        "cash bridge audit is correct"
        if valid
        else "issue set, corrections, citations, closing cash, or residual is incorrect",
    )
