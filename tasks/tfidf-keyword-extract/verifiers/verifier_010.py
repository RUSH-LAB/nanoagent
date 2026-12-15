"""Use case 010 of tfidf-keyword-extract: the speech recognition papers of 2016 in the attached LREC 2016-2018 reading list, top 12."""

from keywords import check_terms, expected_lines

TOPIC = "speech recognition"
FIRST_YEAR, LAST_YEAR, K = 2016, 2016, 12
EXPECTED = expected_lines("010", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "010", TOPIC, FIRST_YEAR, LAST_YEAR, K)
