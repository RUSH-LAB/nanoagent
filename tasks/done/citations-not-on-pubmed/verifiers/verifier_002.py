"""Use case 002 of citations-not-on-pubmed: a methods paper's list with no DOIs, matched by citation."""

from refs import answer, check_answer

# Each reference of references.txt: the lookup the skill makes (its DOI if it gives one, else journal|year|volume|
# first page|first author) and what PubMed answered, saved once from the live E-utilities.
REFERENCES = {
    1: ('citation', 'J Biol Chem|1951|193|265|Lowry', 'resolved'),
    2: ('citation', 'Anal Biochem|1976|72|248|Bradford', 'resolved'),
    3: ('citation', 'Nature|1970|227|680|Laemmli', 'resolved'),
    4: ('citation', 'Biometrika|1965|52|591|Shapiro', 'not_found'),
    5: ('citation', 'Science|1988|239|487|Saiki', 'resolved'),
    6: ('citation', 'Ann Math Stat|1947|18|50|Mann', 'not_found'),
}
EXPECTED = answer(REFERENCES)


def check(run):
    return check_answer(run, EXPECTED)
