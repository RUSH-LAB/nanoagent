"""Use case 007 of lsh-ast-shingler: an LRU cache with del statements and augmented assignments, where Delete counts but its Del context does not."""

from shingles import check_file, expected

EXPECTED = expected("007", "jordan_lru.py", 4)


def check(run):
    return check_file(run, EXPECTED)
