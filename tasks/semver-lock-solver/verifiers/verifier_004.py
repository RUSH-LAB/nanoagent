"""Use case 004 of semver-lock-solver: the highest lock for the registry and requirements in its files."""

from lock import check_answer, expected

EXPECTED = expected("004")


def check(run):
    return check_answer(run, EXPECTED)
