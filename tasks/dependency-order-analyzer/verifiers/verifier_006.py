"""Use case 006 of dependency-order-analyzer: the start order of docker-compose.yml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'docker-compose.yml'
EXPECTED = expected("006", NAME)


def check(run):
    return check_answer(run, "006", NAME, EXPECTED)
