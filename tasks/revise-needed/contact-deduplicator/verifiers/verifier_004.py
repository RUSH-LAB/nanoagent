"""Use case 004 of contact-deduplicator: the duplicate contacts in Contacts.vcf, read as numbers of Australia."""

from contacts import check_lines, expected

EXPECTED = expected("004", "Contacts.vcf", "AU")


def check(run):
    return check_lines(run, EXPECTED)
