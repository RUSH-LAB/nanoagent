"""Use case 010 of rsu-next-vest: 10/20/30/40 yearly shares vesting quarterly, a grant still pending acceptance that
counts, a forfeited grant and an option left out, and no withholding."""

from rundate import today
from vesting import CASES, check_answer, expected

# The price, as the message gives it; nothing is withheld.
EXPECTED = expected(CASES / "010", today, price="22.48")


def check(run):
    return check_answer(run, EXPECTED)
