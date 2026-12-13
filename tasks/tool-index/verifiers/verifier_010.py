"""Use case 010 of tool-index: tools generated from an OpenAPI spec: camelCase names and Markdown descriptions whose newlines collapse into one line."""

from index import check_answer, expected

EXPECTED = expected("010", ("orders-api-tools.json",))


def check(run):
    return check_answer(run, EXPECTED)
