"""Use case 010 of dependency-ordering: a loop of six jobs, no two of which need each other, beside jobs that can run."""

from workflows import check_order, expected

EXPECTED = expected("010", "ci.yml")


def check(run):
    return check_order(run, "010", "ci.yml")
