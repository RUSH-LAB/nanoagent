"""Use case 007 of tool-index: three servers' tool lists with names repeated across them: each repeated name once, and no name that differs only in case."""

from index import check_answer, expected

EXPECTED = expected("007", ("calendar.json", "mail.json", "contacts.json"))


def check(run):
    return check_answer(run, EXPECTED)
