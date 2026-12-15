"""Use case 009 of citations-not-on-pubmed: the same paper is unmatched once by a DOI PubMed does not have and again by its citation, and those are different lookups."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities on 2026-12-09.
REFERENCES = {
    1: ('doi', '10.1214/aoms/1177730491', 'not_found'),
    2: ('citation', 'Ann Math Stat|1947|18|50|Mann', 'not_found'),
    3: ('citation', 'Biometrics|1977|33|159|Landis', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
