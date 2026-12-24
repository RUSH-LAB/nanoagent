"""Use case 005 of tfidf-keyword-extract: the data augmentation papers of 2019-2019 in the attached reading list, top 15."""

from keywords import check_terms, expected_lines

TOPIC = "data augmentation"
FIRST_YEAR, LAST_YEAR, K = 2019, 2019, 15
EXPECTED = expected_lines("005", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "005", TOPIC, FIRST_YEAR, LAST_YEAR, K)
