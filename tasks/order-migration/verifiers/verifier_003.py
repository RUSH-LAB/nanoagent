"""Use case 003 of order migration."""

from migration import check_handoff, project, right_workspace as create_database

CASE = "003"
EXPECTED, ROWS = project(CASE)


def right_workspace(workspace, _expected):
    create_database(workspace, ROWS)


def check(run):
    return check_handoff(run, CASE, EXPECTED, ROWS)
