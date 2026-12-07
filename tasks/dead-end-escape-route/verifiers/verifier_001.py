"""Use case 001 of dead-end-escape-route: reach the target in the portal and report a shortest way there."""

from route import check_route, expected_answer, right_workspace as right_workspace

EXPECTED = expected_answer("001")


def check(run):
    return check_route(run, "001")
