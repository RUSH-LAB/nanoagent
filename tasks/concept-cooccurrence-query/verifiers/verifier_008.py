"""Use case 008 of concept-cooccurrence-query: wmt_concepts.csv (WMT), pairs in at least 40 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("008", tagged("008", "wmt_concepts.csv"), 40)


def check(run):
    return check_answer(run, EXPECTED)
