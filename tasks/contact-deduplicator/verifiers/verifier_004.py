"""Use case 004 of contact-deduplicator: the duplicate contacts in Contacts.vcf."""

from contacts import check_lines, expected

EXPECTED = expected("004", 'Contacts.vcf')


def check(run):
    return check_lines(run, EXPECTED)
