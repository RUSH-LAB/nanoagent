"""Use case 010 of dormant-source-report: the dormant sources of the health and research teams, fiscal Q2 2026."""

from dormant import check_report, expected_lines, fiscal_quarter, read_all

# The period the person names, first and last day, and the teams they ask about (none: every team).
PERIOD, TEAMS = fiscal_quarter(2, 2026), ("health", "research")
EXPECTED = expected_lines("010", PERIOD, TEAMS)


def right_workspace(workspace, expected):
    read_all(workspace, PERIOD)


def check(run):
    return check_report(run, "010", EXPECTED, PERIOD)
