"""Use case 010 of concept-cooccurrence-query: wnut2020_concepts.csv (WNUT 2020), pairs in at least 3 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("010", tagged("010", "wnut2020_concepts.csv"), 3)


def check(run):
    return check_answer(run, EXPECTED)
