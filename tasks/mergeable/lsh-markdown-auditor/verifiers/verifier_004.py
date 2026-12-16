"""Use case 004 of lsh-markdown-auditor: every Python block of lesson7.md."""

from snippets import answer, check_answer

EXPECTED = answer("004", "lesson7.md")


def check(run):
    return check_answer(run, EXPECTED)
