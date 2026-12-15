"""Use case 009 of duplicate-bridge-scorer: results told in words, board 30: nobody vulnerable, doubled saves five and four down against slams bid, missed and defeated."""

from scores import check_scores, from_words

# What the message says: each table's contract, declarer and tricks.
RESULTS = [(1, "6H", "S", 12), (2, "7CX", "W", 8), (3, "6NT", "N", 12), (4, "4H", "S", 12),
           (5, "6H", "N", 11), (6, "7CX", "E", 9)]
EXPECTED = from_words(30, RESULTS)


def check(run):
    return check_scores(run, EXPECTED)
