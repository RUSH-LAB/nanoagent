"""Use case 004 of citations-not-on-pubmed: a merged list that repeats two unmatched references, one with its DOI in capitals."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {
    1: ('doi', '10.1038/nature14539', 'resolved'),
    2: ('doi', '10.1111/j.2517-6161.1972.tb00899.x', 'not_found'),
    3: ('citation', 'Journal of Applied Survey Methods|2019|12|44|Okafor', 'not_found'),
    4: ('doi', '10.1126/science.1225829', 'resolved'),
    5: ('doi', '10.1111/J.2517-6161.1972.TB00899.X', 'not_found'),
    6: ('citation', 'Journal of Applied Survey Methods|2019|12|44|Okafor', 'not_found'),
    7: ('citation', 'Biometrics|1977|33|159|Landis', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
