"""Use case 005 of pt-trade-replay: two rows share an id, so the log is invalid."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("005", 20000.0, {"KO": 72.55, "DIS": 90.95, "AMZN": 184.42, "CRM": 268.75})


def check(run):
    return check_answer(run, EXPECTED)
