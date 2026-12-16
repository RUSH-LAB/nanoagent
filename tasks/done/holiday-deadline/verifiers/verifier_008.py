"""Use case 008 of holiday-deadline: New Zealand over New Year, the count running into the next year."""

from deadlines import check_deadline, expected

# What the message says: 7 business days after 2025-12-22 in NZ-WGN.
EXPECTED = expected("NZ", "NZ-WGN", "2025-12-22", 7)


def check(run):
    return check_deadline(run, EXPECTED)
