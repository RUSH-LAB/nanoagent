"""Use case 007 of pubmed-coauthor-paper-count: PMID 2920, one author, named as a citation rather than a PMID. A different 1975 Sanger paper has two."""

from byline import answer, check_answer

# PubMed ESummary's byline, as (name, authtype), saved once from the live service on 2026-12-09.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ('Sanger F', 'Author')
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
