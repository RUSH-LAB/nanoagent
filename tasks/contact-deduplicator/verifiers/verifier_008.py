"""Use case 008 of contact-deduplicator: the duplicate contacts in Outlook Contacts.csv."""

from contacts import check_lines, expected

EXPECTED = expected("008", 'Outlook Contacts.csv', ('First Name+Last Name', 'E-mail Address', 'Mobile Phone'))


def check(run):
    return check_lines(run, EXPECTED)
