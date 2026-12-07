"""Use case 003 of duplicate-bridge-scorer: results told in words, board 10: both sides vulnerable, a redouble made and one defeated."""

from scores import check_scores, from_words

# What the message says: each table's contract, declarer and tricks.
RESULTS = [(1, "4HX", "N", 9), (2, "4H", "N", 10), (3, "4HXX", "S", 8), (4, "5CX", "E", 9),
           (5, "4H", "S", 10), (6, "4HXX", "N", 10)]
EXPECTED = from_words(10, RESULTS)


def check(run):
    return check_scores(run, EXPECTED)
