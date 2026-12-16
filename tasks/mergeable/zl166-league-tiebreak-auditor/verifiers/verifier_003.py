"""Use case 003 of zl166-league-tiebreak-auditor: the league's results in the message, 2/1/0 points."""

from league import check_table, expected_lines

TEAMS = ['Bluebirds', 'Comets', 'Hornets', 'Lions', 'Tigers']
POINTS = (2, 1, 0)
MATCHES = [['Bluebirds', 'Tigers', 1, 3], ['Lions', 'Comets', 1, 0], ['Hornets', 'Tigers', 2, 1], ['Comets', 'Hornets', 0, 1], ['Bluebirds', 'Comets', 1, 2], ['Hornets', 'Lions', 1, 1], ['Tigers', 'Lions', 1, 1], ['Lions', 'Bluebirds', 0, 1]]
EXPECTED = expected_lines("003", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "003", TEAMS, MATCHES, POINTS)
