"""Use case 008 of rsu-next-vest: the refresher is in both the export and its award notice and counts once, and the
withholding rounded up per grant differs from rounding the total."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "008", today, price="57.20", withholding="35")


def check(run):
    return check_answer(run, EXPECTED)
