"""Use case 008 of dependency-order-analyzer: the start order of compose.yaml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'compose.yaml'
EXPECTED = expected("008", NAME)


def check(run):
    return check_answer(run, "008", NAME, EXPECTED)
