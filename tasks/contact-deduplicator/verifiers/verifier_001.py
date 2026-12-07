"""Use case 001 of contact-deduplicator: the duplicate contacts in contacts.vcf."""

from contacts import check_lines, expected

EXPECTED = expected("001", 'contacts.vcf')


def check(run):
    return check_lines(run, EXPECTED)
