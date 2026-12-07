"""Use case 003 of holiday-deadline: Scotland over Christmas, with 2 January a Scottish holiday."""

from deadlines import check_deadline, expected

# What the message says: 10 business days after 2024-12-20 in GB-SCT.
EXPECTED = expected("GB", "GB-SCT", "2024-12-20", 10)


def check(run):
    return check_deadline(run, EXPECTED)
