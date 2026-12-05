"""Use case 003 of bibtex-hallucination-check: the verdicts follow from its reference.bib and raw.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("003")


def check(run):
    return check_verdicts(run, EXPECTED)
