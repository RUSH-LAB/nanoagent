"""Use case 006 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer

# The companies the prompt lists: (company, funding text, batch). Umber Logistics gives no round text at all.
RECORDS = [
    ("Sorrel Health", "Undisclosed", "W25"),
    ("Tamarack AI", "unknown seed", "S24"),
    ("Umber Logistics", "", "F24"),
]
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
