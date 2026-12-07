"""Use case 004 of cite-every-entry: every catalog source its filter matches, with current, cited values."""

from cite import check_catalog, expected_answer
from cite import right_workspace as make_right

# The filter the prompt asks for.
FILTER = {'access_methods': ['rest']}
EXPECTED = expected_answer("004", FILTER)


def right_workspace(workspace, expected):
    make_right(workspace, FILTER)


def check(run):
    return check_catalog(run, "004", FILTER, EXPECTED)
