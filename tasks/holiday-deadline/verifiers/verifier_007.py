"""Use case 007 of holiday-deadline: Victoria's Friday before the AFL Grand Final, a public holiday only there."""

from deadlines import check_deadline, expected

# What the message says: 5 business days after 2025-09-23 in AU-VIC.
EXPECTED = expected("AU", "AU-VIC", "2025-09-23", 5)


def check(run):
    return check_deadline(run, EXPECTED)
