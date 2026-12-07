"""Use case 005 of holiday-deadline: Washington state, where Columbus Day is only a bank holiday."""

from deadlines import check_deadline, expected

# What the message says: 3 business days after 2026-10-09 in US-WA.
EXPECTED = expected("US", "US-WA", "2026-10-09", 3)


def check(run):
    return check_deadline(run, EXPECTED)
