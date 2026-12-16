"""Use case 010 of holiday-deadline: Texas, where Good Friday is only an optional holiday."""

from deadlines import check_deadline, expected

# What the message says: 4 business days after 2026-03-31 in US-TX.
EXPECTED = expected("US", "US-TX", "2026-03-31", 4)


def check(run):
    return check_deadline(run, EXPECTED)
