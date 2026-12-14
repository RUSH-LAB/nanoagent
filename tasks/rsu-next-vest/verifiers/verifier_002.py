"""Use case 002 of rsu-next-vest: two grants vest together, an option and a cancelled grant are left out, and the
withholding is rounded up per grant."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price and the withholding, as the message gives them.
EXPECTED = expected(CASES / "002", today, price="214.06", withholding="37")


def check(run):
    return check_answer(run, EXPECTED)
