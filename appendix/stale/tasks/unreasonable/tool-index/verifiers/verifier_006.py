"""Use case 006 of tool-index: three servers' tool lists merged into one index: kebab-case names sort before snake_case ones ('-' before '_'), null and blank descriptions."""

from index import check_answer, expected

EXPECTED = expected("006", ("code-host.json", "chat.json", "database.json"))


def check(run):
    return check_answer(run, EXPECTED)
