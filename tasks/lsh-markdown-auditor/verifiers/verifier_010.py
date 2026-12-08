"""Use case 010 of lsh-markdown-auditor: every Python block of CONTRIBUTING.md, the contributing guide of tinyretry."""

from snippets import answer, check_answer

EXPECTED = answer("010", "CONTRIBUTING.md")


def check(run):
    return check_answer(run, EXPECTED)
