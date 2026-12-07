"""Use case 004 of pt-trade-replay: the first log plus a row with an unknown side and one with a negative quantity."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("004", 20000.0, {"KO": 72.0, "DIS": 98.0, "AMZN": 190.0, "CRM": 310.0})


def check(run):
    return check_answer(run, EXPECTED)
