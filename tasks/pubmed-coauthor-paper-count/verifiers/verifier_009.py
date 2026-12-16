"""Use case 009 of pubmed-coauthor-paper-count: PMID 21413222. Editor rows are not Author rows, and a name that is both is counted only on the Author row."""

from byline import answer, check_answer

# PubMed ESummary's byline, as (name, authtype), saved once from the live service on 2026-12-09.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ('Riddle DL', 'Editor'),
    ('Blumenthal T', 'Editor'),
    ('Meyer BJ', 'Editor'),
    ('Priess JR', 'Editor'),
    ('Riddle DL', 'Author'),
    ('Albert PS', 'Author')
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
