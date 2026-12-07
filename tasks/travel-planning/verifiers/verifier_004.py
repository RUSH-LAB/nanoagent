"""Use case 004 of travel-planning: no Rome hotel fits: the cheapest, over budget."""

from trip import check_answer, expected

# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the flights (number, price) and hotels (name, city, nightly price) in the order listed.
EXPECTED = expected("Rome", 700, "GBP", "BA 548", 5, [("BA 548", 210), ("FR 8812", 64)], [("Trastevere", "Rome", 130), ("Monti", "Rome", 112), ("Termini Hostel", "Rome", 99.50)])


def check(run):
    return check_answer(run, EXPECTED)
