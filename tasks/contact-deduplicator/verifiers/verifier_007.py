"""Use case 007 of contact-deduplicator: the duplicate contacts in contacts.csv."""

from contacts import check_lines, expected

EXPECTED = expected("007", 'contacts.csv', ('Name', 'E-mail 1 - Value', 'Phone 1 - Value'))


def check(run):
    return check_lines(run, EXPECTED)
