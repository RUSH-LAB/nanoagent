"""Use case 003 of citations-not-on-pubmed: a meta-analysis's list that PubMed matches in full."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {
    1: ('doi', '10.1371/journal.pmed.1000097', 'resolved'),
    2: ('doi', '10.1136/bmj.n71', 'resolved'),
    3: ('citation', 'Control Clin Trials|1986|7|177|DerSimonian', 'resolved'),
    4: ('citation', 'Stat Med|2002|21|1539|Higgins', 'resolved'),
    5: ('citation', 'BMJ|2003|327|557|Higgins', 'resolved'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
