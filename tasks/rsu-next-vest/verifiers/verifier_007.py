"""Use case 007 of rsu-next-vest: an annual grant without a cliff and a quarterly one at its six-month cliff vest
together; an incentive stock option is left out."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "007", today, price="96.33", withholding="22")


def check(run):
    return check_answer(run, EXPECTED)
