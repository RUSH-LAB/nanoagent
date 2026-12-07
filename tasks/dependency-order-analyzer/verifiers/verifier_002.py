"""Use case 002 of dependency-order-analyzer: the start order of compose.yaml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'compose.yaml'
EXPECTED = expected("002", NAME)


def check(run):
    return check_answer(run, "002", NAME, EXPECTED)
