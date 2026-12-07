"""Use case 002 of pt-trade-replay: nothing can be executed."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("002", 1000.0, {"AAA": 10.0})


def check(run):
    return check_answer(run, EXPECTED)
