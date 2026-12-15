"""Use case 009 of tfidf-keyword-extract: the machine translation papers of 2016-2018 in the attached LREC 2016-2018 reading list, top 10."""

from keywords import check_terms, expected_lines

TOPIC = "machine translation"
FIRST_YEAR, LAST_YEAR, K = 2016, 2018, 10
EXPECTED = expected_lines("009", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "009", TOPIC, FIRST_YEAR, LAST_YEAR, K)
