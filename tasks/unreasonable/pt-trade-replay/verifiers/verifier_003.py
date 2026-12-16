"""Use case 003 of pt-trade-replay: a sale and a purchase on one day, processed in id order."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("003", 1000.0, {"SOFI": 14.7})


def check(run):
    return check_answer(run, EXPECTED)
