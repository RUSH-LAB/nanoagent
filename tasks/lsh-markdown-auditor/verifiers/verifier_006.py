"""Use case 006 of lsh-markdown-auditor: every Python block of pathlib-post.md, the pathlib blog post."""

from snippets import answer, check_answer

EXPECTED = answer("006", "pathlib-post.md")


def check(run):
    return check_answer(run, EXPECTED)
