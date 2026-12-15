"""Use case 009 of dependency-ordering: the workflow as a pull request's patch leaves it, with jobs added, removed and waiting for others."""

from workflows import check_order, expected

EXPECTED = expected("009", "main.yml", patch="184.patch")


def check(run):
    return check_order(run, "009", "main.yml", patch="184.patch")
