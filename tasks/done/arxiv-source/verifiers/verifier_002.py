"""Use case 002 of arxiv-source: Adam by its abstract page link with a version."""

from source import check_run, expected, save_source

EXPECTED = expected("002")


def check(run):
    return check_run(run, "002", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "002")
