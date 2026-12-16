"""Use case 002 of zl166-league-tiebreak-auditor: the league's results (the attached export), 3/1/0 points."""

from league import check_table, expected_lines

TEAMS = ['Harbor Rovers', 'Mill Lane', 'Northside', 'Old Boys', 'Park Rangers', 'Quarry United', 'Riverside', "St. Jude's"]
POINTS = (3, 1, 0)
MATCHES = None  # read from the attached export
EXPECTED = expected_lines("002", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "002", TEAMS, MATCHES, POINTS)
