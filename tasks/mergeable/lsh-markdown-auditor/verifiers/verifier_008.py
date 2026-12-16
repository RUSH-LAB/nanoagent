"""Use case 008 of lsh-markdown-auditor: every Python block of status-codes.md, the old nginx status code post, part ported to Python 3."""

from snippets import answer, check_answer

EXPECTED = answer("008", "status-codes.md")


def check(run):
    return check_answer(run, EXPECTED)
