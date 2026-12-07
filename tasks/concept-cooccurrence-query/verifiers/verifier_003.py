"""Use case 003 of concept-cooccurrence-query: amta_concepts.csv, pairs in at least 13 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("003", tagged("003", "amta_concepts.csv"), 13)


def check(run):
    return check_answer(run, EXPECTED)
