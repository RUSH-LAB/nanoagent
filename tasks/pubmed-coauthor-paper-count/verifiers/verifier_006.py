"""Use case 006 of pubmed-coauthor-paper-count: PMID 942051, a one-author byline, the paper named by its DOI."""

from byline import answer, check_answer

# PubMed ESummary's byline, as (name, authtype), saved once from the live service on 2026-12-09.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ('Bradford MM', 'Author')
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
