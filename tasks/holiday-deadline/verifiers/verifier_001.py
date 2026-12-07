"""Use case 001 of holiday-deadline: the US, Thanksgiving in the way."""

from deadlines import check_deadline, expected

# What the message says: 3 business days after 2024-11-27 in US.
EXPECTED = expected("US", "", "2024-11-27", 3)


def check(run):
    return check_deadline(run, EXPECTED)
