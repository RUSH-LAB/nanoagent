"""Use case 005 of citations-not-on-pubmed: a famous paper cited with a mistyped DOI."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {
    1: ('doi', '10.1016/j.cell.2006.07.024', 'resolved'),
    2: ('doi', '10.1056/NEJMoa2034578', 'not_found'),
    3: ('citation', 'Proc Natl Acad Sci U S A|1977|74|5463|Sanger', 'resolved'),
    4: ('doi', '10.1016/S0022-2836(05)80360-2', 'resolved'),
    5: ('doi', '10.1038/227680a0', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
