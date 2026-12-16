"""Use case 001 of gates-vendor-flight-ranking: a 21:00 departure is not after 9pm, and two banned hotels are the cheapest."""

from booking import check_answer, expected

# What the message says: Dana Whitfield, Seattle to Boston on 7 December, ideally leaving around 9:30pm.
EXPECTED = expected("001", "SEA", "BOS", "2026-12-07", "2026-12-07T21:30")


def check(run):
    return check_answer(run, EXPECTED)
