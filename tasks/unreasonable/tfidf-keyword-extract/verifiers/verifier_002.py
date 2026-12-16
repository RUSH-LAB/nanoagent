"""Use case 002 of tfidf-keyword-extract: the sentiment analysis papers of 2019-2019 in the attached reading list, top 8."""

from keywords import check_terms, expected_lines

TOPIC = "sentiment analysis"
FIRST_YEAR, LAST_YEAR, K = 2019, 2019, 8
EXPECTED = expected_lines("002", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "002", TOPIC, FIRST_YEAR, LAST_YEAR, K)
