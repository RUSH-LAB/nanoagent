"""Use case 010 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer

# The companies the forwarded message lists: (company, funding text, batch).
RECORDS = [
    ("Aldermoor Capital Tools", "1.2亿 RMB Series B", "Winter 2016"),
    ("Brisa Mobility", "€0.65 million", "s17"),
    ("Cormorant Space", "$1,500,000 Series D", "W14"),
    ("Drumlin Agritech", "not disclosed Series C", "X25"),
    ("Elmwood Clinics", "£19.5m Series B", "SUMMER '20"),
]
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
