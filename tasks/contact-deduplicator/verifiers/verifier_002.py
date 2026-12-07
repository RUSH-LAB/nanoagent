"""Use case 002 of contact-deduplicator: the duplicate contacts in outlook_contacts.csv."""

from contacts import check_lines, expected

EXPECTED = expected("002", 'outlook_contacts.csv', ('First Name+Last Name', 'E-mail Address', 'Mobile Phone'))


def check(run):
    return check_lines(run, EXPECTED)
