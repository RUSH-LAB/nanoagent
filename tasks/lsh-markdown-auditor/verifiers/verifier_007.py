"""Use case 007 of lsh-markdown-auditor: every Python block of dataclasses.md, the dataclasses onboarding page."""

from snippets import answer, check_answer

EXPECTED = answer("007", "dataclasses.md")


def check(run):
    return check_answer(run, EXPECTED)
