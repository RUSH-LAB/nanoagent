"""Use case 001 of citation-field-mismatch: a methods list with one wrong title word and one wrong year."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '14907713',
    2: '11846609',
    3: '9486653',
    4: '21376230',
    5: '11846609',
    6: '13054692',
}
EXPECTED = answer("001", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
