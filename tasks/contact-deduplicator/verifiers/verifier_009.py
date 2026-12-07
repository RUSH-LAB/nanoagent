"""Use case 009 of contact-deduplicator: the duplicate contacts in Contacts.vcf."""

from contacts import check_lines, expected

EXPECTED = expected("009", 'Contacts.vcf')


def check(run):
    return check_lines(run, EXPECTED)
