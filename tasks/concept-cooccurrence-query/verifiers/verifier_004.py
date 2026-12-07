"""Use case 004 of concept-cooccurrence-query: acl_anthology_concepts.csv from 2023 on, pairs in at least 150 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("004", tagged("004", "acl_anthology_concepts.csv", 2023), 150)


def check(run):
    return check_answer(run, EXPECTED)
