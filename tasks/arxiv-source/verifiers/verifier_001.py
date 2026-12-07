"""Use case 001 of arxiv-source: the ResNet paper by its arXiv id."""

from source import check_run, expected, save_source

EXPECTED = expected("001")


def check(run):
    return check_run(run, "001", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "001")
