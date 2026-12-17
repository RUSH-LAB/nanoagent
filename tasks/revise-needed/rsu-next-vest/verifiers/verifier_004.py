"""Use case 004 of rsu-next-vest: back-weighted yearly shares (5/15/40/40), one grant mid-schedule and one at its cliff."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "004", today, price="178.90", withholding="30")


def check(run):
    return check_answer(run, EXPECTED)
