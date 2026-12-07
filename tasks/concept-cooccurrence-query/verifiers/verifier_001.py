"""Use case 001 of concept-cooccurrence-query: lrec2020_concepts.csv, pairs in at least 4 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("001", tagged("001", "lrec2020_concepts.csv"), 4)


def check(run):
    return check_answer(run, EXPECTED)
