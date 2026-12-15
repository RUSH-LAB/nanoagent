"""Use case 006 of concept-cooccurrence-query: coling2022_concepts.csv (COLING 2022), pairs in at least 6 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("006", tagged("006", "coling2022_concepts.csv"), 6)


def check(run):
    return check_answer(run, EXPECTED)
