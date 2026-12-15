"""Use case 006 of citations-not-on-pubmed: a mistyped DOI is unmatched even though the citation would hit, and a repeated unmatched citation differs only by spacing."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities on 2026-12-09.
REFERENCES = {
    1: ('doi', '10.1016/0003-2697(76)90527-4', 'not_found'),
    2: ('citation', 'Journal of Applied Survey Methods|2019|12|44|Okafor', 'not_found'),
    3: ('citation', 'J Biol Chem|1951|193|265|Lowry', 'resolved'),
    4: ('citation', 'Journal  of Applied Survey Methods|2019|12|44|Okafor', 'not_found'),
    5: ('doi', '10.1038/nature14539', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
