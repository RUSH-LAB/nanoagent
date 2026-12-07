"""Use case 005 of contact-deduplicator: the duplicate contacts in export.vcf."""

from contacts import check_lines, expected

EXPECTED = expected("005", 'export.vcf')


def check(run):
    return check_lines(run, EXPECTED)
