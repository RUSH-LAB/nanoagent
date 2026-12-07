"""Use case 005 of dependency-order-analyzer: the start order of compose.yml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'compose.yml'
EXPECTED = expected("005", NAME)


def check(run):
    return check_answer(run, "005", NAME, EXPECTED)
