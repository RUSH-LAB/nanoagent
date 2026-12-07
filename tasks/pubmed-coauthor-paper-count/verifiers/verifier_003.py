"""Use case 003 of pubmed-coauthor-paper-count: PMID 32678530, a collective group name heads the byline and is not a person."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID 32678530, as (name, authtype), saved once by the taskgen script.
BYLINE = [{"name": name, "authtype": kind} for name, kind in [
    ("RECOVERY Collaborative Group", "CollectiveName"),
    ("Horby P", "Author"),
    ("Lim WS", "Author"),
    ("Emberson JR", "Author"),
    ("Mafham M", "Author"),
    ("Bell JL", "Author"),
    ("Linsell L", "Author"),
    ("Staplin N", "Author"),
    ("Brightling C", "Author"),
    ("Ustianowski A", "Author"),
    ("Elmahi E", "Author"),
    ("Prudon B", "Author"),
    ("Green C", "Author"),
    ("Felton T", "Author"),
    ("Chadwick D", "Author"),
    ("Rege K", "Author"),
    ("Fegan C", "Author"),
    ("Chappell LC", "Author"),
    ("Faust SN", "Author"),
    ("Jaki T", "Author"),
    ("Jeffery K", "Author"),
    ("Montgomery A", "Author"),
    ("Rowan K", "Author"),
    ("Juszczak E", "Author"),
    ("Baillie JK", "Author"),
    ("Haynes R", "Author"),
    ("Landray MJ", "Author"),
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
