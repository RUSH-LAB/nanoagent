"""Use case 002 of contact-deduplicator: the duplicate contacts in outlook_contacts.csv, read as numbers of Canada."""

from contacts import check_lines, expected

EXPECTED = expected("002", "outlook_contacts.csv", "CA")


def check(run):
    return check_lines(run, EXPECTED)
