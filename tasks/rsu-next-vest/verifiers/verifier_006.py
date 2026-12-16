"""Use case 006 of rsu-next-vest: two award notices; the hire grant's last vest releases what the rounding left, and
an annual refresh vests the same day."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "006", today, price="12.85", withholding="40")


def check(run):
    return check_answer(run, EXPECTED)
