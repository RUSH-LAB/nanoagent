"""Use case 005 of arxiv-source: Maldacena's paper by its old-style id, whose source is one gzipped file."""

from source import check_run, expected, save_source

EXPECTED = expected("005")


def check(run):
    return check_run(run, "005", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "005")
