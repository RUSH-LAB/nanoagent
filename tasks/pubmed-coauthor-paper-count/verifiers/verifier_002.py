"""Use case 002 of pubmed-coauthor-paper-count: PMID 13054692, the two-author Watson and Crick paper, the paper named as the person remembers it."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 13054692, as (name, authtype), saved once by the taskgen script.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ("WATSON JD", "Author"),
    ("CRICK FH", "Author"),
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
