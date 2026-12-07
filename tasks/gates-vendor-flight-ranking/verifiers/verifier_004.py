"""Use case 004 of gates-vendor-flight-ranking: only one Marriott is banned, by name."""

from booking import check_answer, expected

# What the message says: Rosa Delgado, Seattle to Tampa on 23 February, ideally around 9am.
EXPECTED = expected("004", "SEA", "TPA", "2027-02-23", "2027-02-23T09:00")


def check(run):
    return check_answer(run, EXPECTED)
