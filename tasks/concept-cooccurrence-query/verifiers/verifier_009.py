"""Use case 009 of concept-cooccurrence-query: semeval2019_concepts.csv (SemEval 2019), pairs in at least 3 papers."""

from cooccur import answer, check_answer, tagged

# The papers asked about and the threshold, as the prompt states them.
EXPECTED = answer("009", tagged("009", "semeval2019_concepts.csv"), 3)


def check(run):
    return check_answer(run, EXPECTED)
