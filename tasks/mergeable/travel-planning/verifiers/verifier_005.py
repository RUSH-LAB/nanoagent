"""Use case 005 of travel-planning: a total exactly at the budget."""

from trip import check_answer, expected

# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the flights (number, price) and hotels (name, city, nightly price) in the order listed.
EXPECTED = expected("Austin", 999, "USD", "AS 120", 3, [("AS 120", 412.50), ("DL 77", 380)], [("Congress", "Austin", 215), ("SoCo", "Austin", 195.50), ("Domain", "Austin", 160)])


def check(run):
    return check_answer(run, EXPECTED)
