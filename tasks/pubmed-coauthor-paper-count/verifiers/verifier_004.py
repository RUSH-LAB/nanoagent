"""Use case 004 of pubmed-coauthor-paper-count: PMID 33301246, a trial group closes the byline and is not a person, the paper named as the person remembers it."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 33301246, as (name, authtype), saved once by the taskgen script.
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
