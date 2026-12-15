"""Use case 007 of citation-field-mismatch: a single reference whose title was reworded."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '21376230',
}
EXPECTED = answer("007", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
