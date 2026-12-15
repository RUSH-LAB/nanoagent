"""Use case 006 of citation-field-mismatch: two authors swapped, and a citation PubMed does not have."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '13054692',
    2: None,
}
EXPECTED = answer("006", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
