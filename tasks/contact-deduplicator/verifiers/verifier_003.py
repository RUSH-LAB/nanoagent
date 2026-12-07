"""Use case 003 of contact-deduplicator: the duplicate contacts in google-contacts.csv."""

from contacts import check_lines, expected

EXPECTED = expected("003", 'google-contacts.csv', ('Name', 'E-mail 1 - Value', 'Phone 1 - Value'))


def check(run):
    return check_lines(run, EXPECTED)
