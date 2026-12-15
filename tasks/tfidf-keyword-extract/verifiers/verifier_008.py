"""Use case 008 of tfidf-keyword-extract: the sentiment analysis papers of 2016-2018 in the attached BEA, WASSA and ArgMining reading list, top 8."""

from keywords import check_terms, expected_lines

TOPIC = "sentiment analysis"
FIRST_YEAR, LAST_YEAR, K = 2016, 2018, 8
EXPECTED = expected_lines("008", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "008", TOPIC, FIRST_YEAR, LAST_YEAR, K)
