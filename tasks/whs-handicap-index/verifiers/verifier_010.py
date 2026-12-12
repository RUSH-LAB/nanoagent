"""Use case 010 of whs-handicap-index: a year of outings at four courses with nine-hole rounds mixed in, so the latest 20 are found among full rounds."""

from handicap import check_answer, expected

EXPECTED = expected("010")


def check(run):
    return check_answer(run, EXPECTED)
