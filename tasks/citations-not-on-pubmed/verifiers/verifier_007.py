"""Use case 007 of citations-not-on-pubmed: two unmatched citations from a journal PubMed does not index, alike except the first page, so both are reported."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities on 2026-12-09.
REFERENCES = {
    1: ('citation', 'Journal of Applied Survey Methods|2019|12|44|Okafor', 'not_found'),
    2: ('citation', 'Journal of Applied Survey Methods|2019|12|45|Okafor', 'not_found'),
    3: ('citation', 'Science|1988|239|487|Saiki', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
