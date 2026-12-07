"""Use case 001 of tfidf-keyword-extract: the question answering papers of 2018-2019 in the attached reading list, top 10."""

from keywords import check_terms, expected_lines

TOPIC = "question answering"
FIRST_YEAR, LAST_YEAR, K = 2018, 2019, 10
EXPECTED = expected_lines("001", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "001", TOPIC, FIRST_YEAR, LAST_YEAR, K)
