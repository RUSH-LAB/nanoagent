"""Use case 007 of dormant-source-report: the dormant sources of the research team, the first half of fiscal 2026."""

from datetime import date

from dormant import check_report, expected_lines, fiscal_quarter, read_all

# The period the person names, first and last day, and the teams they ask about (none: every team).
PERIOD, TEAMS = (date(2026, 2, 1), fiscal_quarter(2, 2026)[1]), ("research",)
EXPECTED = expected_lines("007", PERIOD, TEAMS)


def right_workspace(workspace, expected):
    read_all(workspace, PERIOD)


def check(run):
    return check_report(run, "007", EXPECTED, PERIOD)
