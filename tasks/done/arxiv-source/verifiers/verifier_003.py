"""Use case 003 of arxiv-source: Batch Normalization by its title."""

from source import check_run, expected, save_source

EXPECTED = expected("003")


def check(run):
    return check_run(run, "003", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "003")
