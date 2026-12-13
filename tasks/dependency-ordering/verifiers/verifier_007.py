"""Use case 007 of dependency-ordering: only what production-fix needs, directly or through other jobs, without production-fix itself."""

from workflows import check_order, expected

EXPECTED = expected("007", "deploy.yml", before="production-fix")


def check(run):
    return check_order(run, "007", "deploy.yml", before="production-fix")
