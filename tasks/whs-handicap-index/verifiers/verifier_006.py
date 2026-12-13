"""Use case 006 of whs-handicap-index: weather-shortened rounds: thirteen holes don't count, fourteen do, leaving exactly 20."""

from handicap import check_answer, expected

EXPECTED = expected("006")


def check(run):
    return check_answer(run, EXPECTED)
