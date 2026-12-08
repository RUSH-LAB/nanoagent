"""Use case 006 of holiday-deadline: Quebec, where the Fete nationale is a regional public holiday next to Canada Day."""

from deadlines import check_deadline, expected

# What the message says: 10 business days after 2025-06-17 in CA-QC.
EXPECTED = expected("CA", "CA-QC", "2025-06-17", 10)


def check(run):
    return check_deadline(run, EXPECTED)
