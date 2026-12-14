"""Use case 003 of rsu-next-vest: an award notice whose one-year cliff is the next vest, with no withholding."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price, as the message gives it; it mentions no withholding.
EXPECTED = expected(CASES / "003", today, price="41.07")


def check(run):
    return check_answer(run, EXPECTED)
