"""Use case 001 of dependency-order-analyzer: the start order of docker-compose.yml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'docker-compose.yml'
EXPECTED = expected("001", NAME)


def check(run):
    return check_answer(run, "001", NAME, EXPECTED)
