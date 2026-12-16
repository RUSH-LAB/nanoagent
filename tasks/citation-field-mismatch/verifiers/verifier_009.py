"""Use case 009 of citation-field-mismatch: the coronavirus paper with a wrong title word and a short initial, and the RNAi paper missing its last author."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '32015507',
    2: '9486653',
}
EXPECTED = answer("009", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
