"""Use case 004 of ce52-booklet-page-imposer: a 9 page recipe booklet with the inside front cover blank, its pages in reading order."""

from booklet import BLANK, answer, check_answer

PAGES = [1, BLANK, 2, 3, 4, 5, 6, 7, 8, 9]
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
