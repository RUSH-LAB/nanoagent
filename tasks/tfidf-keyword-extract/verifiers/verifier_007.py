"""Use case 007 of tfidf-keyword-extract: the dialogue systems papers of 2016-2019 in the attached SIGDIAL and INLG reading list, top 8."""

from keywords import check_terms, expected_lines

TOPIC = "dialogue systems"
FIRST_YEAR, LAST_YEAR, K = 2016, 2019, 8
EXPECTED = expected_lines("007", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "007", TOPIC, FIRST_YEAR, LAST_YEAR, K)
