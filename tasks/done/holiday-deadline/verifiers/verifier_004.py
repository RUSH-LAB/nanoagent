"""Use case 004 of holiday-deadline: Uri over New Year, where 2 January and Epiphany are not public holidays."""

from deadlines import check_deadline, expected

# What the message says: 5 business days after 2024-12-30 in CH-UR.
EXPECTED = expected("CH", "CH-UR", "2024-12-30", 5)


def check(run):
    return check_deadline(run, EXPECTED)
