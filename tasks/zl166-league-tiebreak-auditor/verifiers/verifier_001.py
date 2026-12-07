"""Use case 001 of zl166-league-tiebreak-auditor: the league's results in the message, 3/1/0 points."""

from league import check_table, expected_lines

TEAMS = ['Athletic', 'Borough', 'Celtic', 'Dynamo', 'Eagles', 'Falcons']
POINTS = (3, 1, 0)
MATCHES = [['Dynamo', 'Celtic', 2, 1], ['Eagles', 'Celtic', 1, 1], ['Athletic', 'Eagles', 1, 1], ['Borough', 'Celtic', 4, 1], ['Dynamo', 'Eagles', 1, 1], ['Dynamo', 'Falcons', 1, 0], ['Athletic', 'Falcons', 1, 2], ['Borough', 'Eagles', 0, 1], ['Falcons', 'Eagles', 2, 2], ['Borough', 'Athletic', 1, 2]]
EXPECTED = expected_lines("001", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "001", TEAMS, MATCHES, POINTS)
