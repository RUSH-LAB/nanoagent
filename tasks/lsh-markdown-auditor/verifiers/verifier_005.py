"""Use case 005 of lsh-markdown-auditor: every Python block of appendix_b.md."""

from snippets import answer, check_answer

EXPECTED = answer("005", "appendix_b.md")


def check(run):
    return check_answer(run, EXPECTED)
