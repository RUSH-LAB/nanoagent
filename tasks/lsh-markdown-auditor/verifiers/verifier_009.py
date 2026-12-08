"""Use case 009 of lsh-markdown-auditor: every Python block of lab6.md, the lab 6 handout, its blocks inside list items."""

from snippets import answer, check_answer

EXPECTED = answer("009", "lab6.md")


def check(run):
    return check_answer(run, EXPECTED)
