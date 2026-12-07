"""Use case 001 of pubmed-coauthor-paper-count: PMID 9486653, a small byline, the paper named by its DOI."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 9486653, as (name, authtype), saved once by the taskgen script.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ("Fire A", "Author"),
    ("Xu S", "Author"),
    ("Montgomery MK", "Author"),
    ("Kostas SA", "Author"),
    ("Driver SE", "Author"),
    ("Mello CC", "Author"),
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
