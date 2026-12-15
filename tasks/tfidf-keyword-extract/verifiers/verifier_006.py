"""Use case 006 of tfidf-keyword-extract: the sentiment analysis papers of 2016-2017 in the attached SemEval 2016-2017 reading list, top 10."""

from keywords import check_terms, expected_lines

TOPIC = "sentiment analysis"
FIRST_YEAR, LAST_YEAR, K = 2016, 2017, 10
EXPECTED = expected_lines("006", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "006", TOPIC, FIRST_YEAR, LAST_YEAR, K)
