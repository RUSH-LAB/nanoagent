"""Use case 010 of citations-not-on-pubmed: one unmatched DOI is repeated in another case, so it is reported once."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities on 2026-12-09.
REFERENCES = {
    1: ('doi', '10.1214/aoms/1177730491', 'not_found'),
    2: ('doi', '10.1056/NEJMoa2034577', 'resolved'),
    3: ('doi', '10.1214/AOMS/1177730491', 'not_found'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
