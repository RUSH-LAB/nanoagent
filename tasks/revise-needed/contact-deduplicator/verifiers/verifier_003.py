"""Use case 003 of contact-deduplicator: the duplicate contacts in google-contacts.csv, read as numbers of the United States."""

from contacts import check_lines, expected

EXPECTED = expected("003", "google-contacts.csv", "US")


def check(run):
    return check_lines(run, EXPECTED)
