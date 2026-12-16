"""Use case 004 of citation-field-mismatch: a short list whose titles differ from PubMed only by case."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '13054692',
    2: '11846609',
    3: '21376230',
}
EXPECTED = answer("004", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
