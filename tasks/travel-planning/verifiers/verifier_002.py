"""Use case 002 of travel-planning: a cheap hotel in another city, and the first Denver hotel over the limit."""

from trip import check_answer, expected

# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the flights (number, price) and hotels (name, city, nightly price) in the order listed.
EXPECTED = expected("Denver", 1450, "USD", "UA 410", 4, [("UA 388", 289), ("UA 410", 342), ("WN 1022", 199)], [("Larimer Square Hotel", "Denver", 310), ("Union Station Hotel", "Denver", 265), ("Cherry Creek Inn", "Denver", 189), ("Boulder Creek Lodge", "Boulder", 120), ("Airport Hampton", "Denver", 149)])


def check(run):
    return check_answer(run, EXPECTED)
