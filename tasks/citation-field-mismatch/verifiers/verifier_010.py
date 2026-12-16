"""Use case 010 of citation-field-mismatch: the vaccine paper under the journal's full name, and the DNA paper with the wrong year."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '33301246',
    2: '13054692',
}
EXPECTED = answer("010", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
