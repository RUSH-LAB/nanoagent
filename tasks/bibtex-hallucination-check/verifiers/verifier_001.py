"""Use case 001 of bibtex-hallucination-check: the verdicts follow from its library.bib and draft_refs.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("001", "draft_refs.bib")


def check(run):
    return check_verdicts(run, EXPECTED)
