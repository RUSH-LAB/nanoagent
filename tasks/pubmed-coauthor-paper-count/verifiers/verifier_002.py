"""Use case 002 of pubmed-coauthor-paper-count: PMID 22955616, the byline is only the ENCODE Project Consortium, so no personal author at all, the paper named as the person remembers it."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 22955616, as (name, authtype), saved once by the taskgen script.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ("ENCODE Project Consortium", "CollectiveName"),
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
