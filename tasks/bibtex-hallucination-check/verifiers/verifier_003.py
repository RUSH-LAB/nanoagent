"""Use case 003 of bibtex-hallucination-check: the verdicts follow from its library.bib and llm_output.bib."""

from bibcheck import case_verdicts, check_verdicts

EXPECTED = case_verdicts("003", "llm_output.bib")


def check(run):
    return check_verdicts(run, EXPECTED)
