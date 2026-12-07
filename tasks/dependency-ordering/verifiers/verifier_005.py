"""Use case 005 of dependency-ordering: build-ui waits on codegen, which waits on build-api."""

from workflows import check_order, expected

EXPECTED = expected("005", "monorepo.yml")


def check(run):
    return check_order(run, "005", "monorepo.yml")
