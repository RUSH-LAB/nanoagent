"""Use case 003 of gates-vendor-flight-ranking: the vendor asks for economy, but the ceiling is business."""

from booking import check_answer, expected

# What the message says: Tomás Herrera, Seattle to Mexico City on 19 January, ideally around 8am.
EXPECTED = expected("003", "SEA", "MEX", "2027-01-19", "2027-01-19T08:00")


def check(run):
    return check_answer(run, EXPECTED)
