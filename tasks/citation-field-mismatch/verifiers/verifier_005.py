"""Use case 005 of citation-field-mismatch: et al after a complete author list, and a year plus a wrong journal on another paper."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '9486653',
    2: '21376230',
    3: '11237011',
    4: '23945592',
}
EXPECTED = answer("005", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
