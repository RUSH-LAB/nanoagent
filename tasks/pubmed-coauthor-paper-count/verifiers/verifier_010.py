"""Use case 010 of pubmed-coauthor-paper-count: PMID 33301246, named by its DOI. The trial group at the end of the byline is not a person."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 33301246, as (name, authtype). Author and CollectiveName counts rechecked on 2026-12-09.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ("Polack FP", "Author"),
    ("Thomas SJ", "Author"),
    ("Kitchin N", "Author"),
    ("Absalon J", "Author"),
    ("Gurtman A", "Author"),
    ("Lockhart S", "Author"),
    ("Perez JL", "Author"),
    ("Pérez Marc G", "Author"),
    ("Moreira ED", "Author"),
    ("Zerbini C", "Author"),
    ("Bailey R", "Author"),
    ("Swanson KA", "Author"),
    ("Roychoudhury S", "Author"),
    ("Koury K", "Author"),
    ("Li P", "Author"),
    ("Kalina WV", "Author"),
    ("Cooper D", "Author"),
    ("Frenck RW Jr", "Author"),
    ("Hammitt LL", "Author"),
    ("Türeci Ö", "Author"),
    ("Nell H", "Author"),
    ("Schaefer A", "Author"),
    ("Ünal S", "Author"),
    ("Tresnan DB", "Author"),
    ("Mather S", "Author"),
    ("Dormitzer PR", "Author"),
    ("Şahin U", "Author"),
    ("Jansen KU", "Author"),
    ("Gruber WC", "Author"),
    ("C4591001 Clinical Trial Group", "CollectiveName"),
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
