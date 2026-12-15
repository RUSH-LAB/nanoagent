"""Use case 008 of pubmed-coauthor-paper-count: PMID 13054692, two authors, the paper named as the person remembers it."""

from byline import answer, check_answer

# PubMed ESummary's byline, as (name, authtype), saved once from the live service on 2026-12-09.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ('WATSON JD', 'Author'),
    ('CRICK FH', 'Author')
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
