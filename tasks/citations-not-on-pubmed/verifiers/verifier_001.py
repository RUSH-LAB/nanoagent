"""Use case 001 of citations-not-on-pubmed: a clinical paper's list, where two statistics references are not in PubMed."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {
    1: ('doi', '10.1056/NEJMoa2034577', 'resolved'),
    2: ('doi', '10.1038/s41586-020-2012-7', 'resolved'),
    3: ('doi', '10.1006/meth.2001.1262', 'resolved'),
    4: ('doi', '10.1080/01621459.1958.10501452', 'not_found'),
    5: ('citation', 'J Stat Softw|2015|67|1|Bates', 'not_found'),
    6: ('citation', 'Biometrics|1977|33|159|Landis', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
