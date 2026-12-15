"""Use case 002 of citation-field-mismatch: a retyped author list, one wrong initial and one dropped coauthor."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '33301246',
    2: '9486653',
    3: '21376230',
    4: '32015507',
}
EXPECTED = answer("002", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
