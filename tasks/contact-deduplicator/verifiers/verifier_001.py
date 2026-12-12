"""Use case 001 of contact-deduplicator: the duplicate contacts in contacts.vcf, read as numbers of the United States."""

from contacts import check_lines, expected

EXPECTED = expected("001", "contacts.vcf", "US")


def check(run):
    return check_lines(run, EXPECTED)
