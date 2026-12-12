"""Use case 004 of bibtex-hallucination-check: the verdicts follow from its library.bib and bibliography.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("004", "bibliography.bib")


def check(run):
    return check_verdicts(run, EXPECTED)
