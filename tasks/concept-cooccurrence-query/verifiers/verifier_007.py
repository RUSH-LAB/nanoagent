"""Use case 007 of concept-cooccurrence-query: naacl_concepts.csv from 2021 on (NAACL from 2021 on), pairs in at least 15 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("007", tagged("007", "naacl_concepts.csv", 2021), 15)


def check(run):
    return check_answer(run, EXPECTED)
