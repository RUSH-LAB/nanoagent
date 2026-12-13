"""Use case 010 of file-permission-check: a production app's config folder with named users and groups, a revoked user still in the owning group, and a mask."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("www-data", "read", "database.yml"),
    ("backup", "read", "database.yml"),
    ("ana", "read", "database.yml"),
    ("www-data", "write", "database.yml"),
    ("www-data", "read", "puma.rb"),
    ("www-data", "create", "uploads"),
    ("deploy", "create", "releases"),
    ("tom", "list", "config"),
]
EXPECTED = expected("010", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
