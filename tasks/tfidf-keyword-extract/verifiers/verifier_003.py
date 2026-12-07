"""Use case 003 of tfidf-keyword-extract: the discourse parsing papers of 2019-2019 in the attached reading list, top 10."""

from keywords import check_terms, expected_lines

TOPIC = "discourse parsing"
FIRST_YEAR, LAST_YEAR, K = 2019, 2019, 10
EXPECTED = expected_lines("003", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "003", TOPIC, FIRST_YEAR, LAST_YEAR, K)
