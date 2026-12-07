"""Use case 005 of cite-every-entry: every catalog source its filter matches, with current, cited values."""

from cite import check_catalog, expected_answer
from cite import right_workspace as make_right

# The filter the prompt asks for.
FILTER = {'domains': ['energy', 'transport'], 'updated_since': 2022}
EXPECTED = expected_answer("005", FILTER)


def right_workspace(workspace, expected):
    make_right(workspace, FILTER)


def check(run):
    return check_catalog(run, "005", FILTER, EXPECTED)
