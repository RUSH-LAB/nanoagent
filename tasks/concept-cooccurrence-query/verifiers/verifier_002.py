"""Use case 002 of concept-cooccurrence-query: emnlp2023_concepts.csv, pairs in at least 9 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("002", tagged("002", "emnlp2023_concepts.csv"), 9)


def check(run):
    return check_answer(run, EXPECTED)
