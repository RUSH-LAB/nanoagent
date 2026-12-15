"""Use case 003 of citation-field-mismatch: one journal written in full, one journal that is the wrong title, and a shortened paper title."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '33301246',
    2: '32015507',
    3: '14907713',
    4: '13054692',
}
EXPECTED = answer("003", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
