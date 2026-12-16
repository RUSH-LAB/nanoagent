"""Use case 009 of tool-index: a platform team's tools: names with digits, hyphens, underscores and capitals, and accented descriptions cut by characters."""

from index import check_answer, expected

EXPECTED = expected("009", ("platform-tools.json",))


def check(run):
    return check_answer(run, EXPECTED)
