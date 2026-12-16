"""Use case 006 of dormant-source-report: the dormant sources of the climate team, July to September 2026."""

from datetime import date

from dormant import check_report, expected_lines, read_all

# The period the person names, first and last day, and the teams they ask about (none: every team).
PERIOD, TEAMS = (date(2026, 7, 1), date(2026, 9, 30)), ("climate",)
EXPECTED = expected_lines("006", PERIOD, TEAMS)


def right_workspace(workspace, expected):
    read_all(workspace, PERIOD)


def check(run):
    return check_report(run, "006", EXPECTED, PERIOD)
