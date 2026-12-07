"""Use case 005 of pt-trade-replay: two rows share an id, so the log is invalid."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("005", 20000.0, {"AAA": 72.0, "BBB": 98.0, "CCC": 190.0, "DDD": 310.0})


def check(run):
    return check_answer(run, EXPECTED)
