"""Use case 005 of rsu-next-vest: the person leaves before the next quarterly vest and an old grant is fully vested,
so nothing vests."""

from rundate import day, today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them, and the last day it names.
EXPECTED = expected(CASES / "005", today, price="88.40", withholding="25", last_day=day("+1m+14d>work", today))


def check(run):
    return check_answer(run, EXPECTED)
