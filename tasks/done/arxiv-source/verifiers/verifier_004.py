"""Use case 004 of arxiv-source: the original GAN paper by its authors, topic and year."""

from source import check_run, expected, save_source

EXPECTED = expected("004")


def check(run):
    return check_run(run, "004", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "004")
