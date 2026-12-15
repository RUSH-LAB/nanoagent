"""Use case 005 of bibtex-hallucination-check: the verdicts follow from its library.bib and generated.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("005", "generated.bib")


def check(run):
    return check_verdicts(run, EXPECTED)
