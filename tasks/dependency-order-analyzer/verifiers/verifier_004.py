"""Use case 004 of dependency-order-analyzer: the start order of docker-compose.prod.yml's services, or a cycle in it."""

from compose import check_answer, expected

NAME = 'docker-compose.prod.yml'
EXPECTED = expected("004", NAME)


def check(run):
    return check_answer(run, "004", NAME, EXPECTED)
