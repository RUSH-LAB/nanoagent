"""Use case 009 of holiday-deadline: France in May: two public holidays on weekdays, and Ascension the day after the deadline."""

from deadlines import check_deadline, expected

# What the message says: 20 business days after 2025-04-28 in FR.
EXPECTED = expected("FR", "", "2025-04-28", 20)


def check(run):
    return check_deadline(run, EXPECTED)
