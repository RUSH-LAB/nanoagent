"""Use case 004 of tfidf-keyword-extract: the text normalization papers of 2018-2019 in the attached reading list, top 6."""

from keywords import check_terms, expected_lines

TOPIC = "text normalization"
FIRST_YEAR, LAST_YEAR, K = 2018, 2019, 6
EXPECTED = expected_lines("004", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "004", TOPIC, FIRST_YEAR, LAST_YEAR, K)
