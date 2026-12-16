"""Use case 002 of holiday-deadline: Bavaria, where Epiphany is a public holiday but not nationwide."""

from deadlines import check_deadline, expected

# What the message says: 5 business days after 2025-01-02 in DE-BY.
EXPECTED = expected("DE", "DE-BY", "2025-01-02", 5)


def check(run):
    return check_deadline(run, EXPECTED)
