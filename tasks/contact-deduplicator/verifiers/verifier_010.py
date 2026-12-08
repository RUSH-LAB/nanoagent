"""Use case 010 of contact-deduplicator: the duplicate contacts in google_contacts.csv."""

from contacts import check_lines, expected

EXPECTED = expected("010", 'google_contacts.csv', ('Name', 'E-mail 1 - Value', 'Phone 1 - Value'))


def check(run):
    return check_lines(run, EXPECTED)
