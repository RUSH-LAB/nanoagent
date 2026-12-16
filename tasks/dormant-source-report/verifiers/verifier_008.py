"""Use case 008 of dormant-source-report: the dormant sources of the energy team, fiscal Q3 2026."""

from dormant import check_report, expected_lines, fiscal_quarter, read_all

# The period the person names, first and last day, and the teams they ask about (none: every team).
PERIOD, TEAMS = fiscal_quarter(3, 2026), ("energy",)
EXPECTED = expected_lines("008", PERIOD, TEAMS)


def right_workspace(workspace, expected):
    read_all(workspace, PERIOD)


def check(run):
    return check_report(run, "008", EXPECTED, PERIOD)
