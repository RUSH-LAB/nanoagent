"""Use case 005 of gates-vendor-flight-ranking: an international trip whose long flight is the domestic leg."""

from booking import check_answer, expected

# What the message says: Leilani Akana, Honolulu to Toronto on 18 February, ideally around 8am.
EXPECTED = expected("005", "HNL", "YYZ", "2027-02-18", "2027-02-18T08:00")


def check(run):
    return check_answer(run, EXPECTED)
