"""Use case 002 of bibtex-hallucination-check: the verdicts follow from its library.bib and survey_citations.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("002", "survey_citations.bib")


def check(run):
    return check_verdicts(run, EXPECTED)
