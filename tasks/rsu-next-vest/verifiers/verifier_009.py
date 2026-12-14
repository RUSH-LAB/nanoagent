"""Use case 009 of rsu-next-vest: the last day is the next vest date (or the working day after), so the vest counts;
one grant reaches its cliff that day."""

from rundate import day, today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them, and the last day it names.
EXPECTED = expected(CASES / "009", today, price="305.12", withholding="22", last_day=day("+2m>work", today))


def check(run):
    return check_answer(run, EXPECTED)
