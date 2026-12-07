"""Use case 002 of lsh-markdown-auditor: every Python block of README.md."""

from snippets import answer, check_answer

EXPECTED = answer("002", "README.md")


def check(run):
    return check_answer(run, EXPECTED)
