"""Use case 003 of lsh-markdown-auditor: every Python block of week4_notes.md."""

from snippets import answer, check_answer

EXPECTED = answer("003", "week4_notes.md")


def check(run):
    return check_answer(run, EXPECTED)
