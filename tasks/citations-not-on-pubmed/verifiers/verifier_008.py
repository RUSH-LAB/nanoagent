"""Use case 008 of citations-not-on-pubmed: a lower-case journal and an upper-case DOI both still match, so nothing is unresolved."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities on 2026-12-09.
REFERENCES = {
    1: ('citation', 'nature|1970|227|680|laemmli', 'resolved'),
    2: ('doi', '10.1038/NATURE14539', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
