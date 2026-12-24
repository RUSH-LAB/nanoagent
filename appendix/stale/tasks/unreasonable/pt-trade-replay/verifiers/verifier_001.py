"""Use case 001 of pt-trade-replay: FIFO across two lots, a sale of more than held and a purchase beyond the cash."""

from replay import check_answer, expected

# The starting cash and the final prices, as the message gives them.
EXPECTED = expected("001", 20000.0, {"KO": 72.55, "DIS": 90.95, "AMZN": 184.42, "CRM": 268.75})


def check(run):
    return check_answer(run, EXPECTED)
