"""Use case 001 of lsh-markdown-auditor: every Python block of sorting.md."""

from snippets import answer, check_answer

EXPECTED = answer("001", "sorting.md")


def check(run):
    return check_answer(run, EXPECTED)
