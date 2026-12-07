"""Use case 001 of pt-trade-replay: FIFO across two lots, a sale of more than held and a purchase beyond the cash."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("001", 20000.0, {"KO": 72.0, "DIS": 98.0, "AMZN": 190.0, "CRM": 310.0})


def check(run):
    return check_answer(run, EXPECTED)
