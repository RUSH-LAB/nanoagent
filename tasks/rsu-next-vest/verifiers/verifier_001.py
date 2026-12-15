"""Use case 001 of rsu-next-vest: one grant past its cliff, monthly, whose tranches the rounding makes uneven."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "001", today, price="63.18", withholding="22")


def check(run):
    return check_answer(run, EXPECTED)
