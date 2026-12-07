"""Use case 006 of contact-deduplicator: the duplicate contacts in iPhone Contacts.vcf."""

from contacts import check_lines, expected

EXPECTED = expected("006", 'iPhone Contacts.vcf')


def check(run):
    return check_lines(run, EXPECTED)
