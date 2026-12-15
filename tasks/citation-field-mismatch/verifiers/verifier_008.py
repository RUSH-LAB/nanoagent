"""Use case 008 of citation-field-mismatch: the protein assay with one initial dropped, cited beside the RNAi paper."""

from audit import answer, check_answer

# PubMed PMID for the one record each reference looks up, or None when that lookup is not a single record.
LOOKUPS = {
    1: '14907713',
    2: '9486653',
}
EXPECTED = answer("008", LOOKUPS)


def check(run):
    return check_answer(run, EXPECTED)
