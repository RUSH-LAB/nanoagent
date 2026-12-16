"""Use case 001 of zl166-league-tiebreak-auditor: the league's results in the message, 3/1/0 points."""

from league import check_table, expected_lines

TEAMS = ['Athletico Lager', 'Borussia Teeth', 'Clean Sheets', 'Dynamo Kev', 'Inter Ya Nan', 'Real Sociable']
POINTS = (3, 1, 0)
MATCHES = [['Dynamo Kev', 'Clean Sheets', 2, 1], ['Inter Ya Nan', 'Clean Sheets', 1, 1], ['Athletico Lager', 'Inter Ya Nan', 1, 1], ['Borussia Teeth', 'Clean Sheets', 4, 1], ['Dynamo Kev', 'Inter Ya Nan', 1, 1], ['Dynamo Kev', 'Real Sociable', 1, 0], ['Athletico Lager', 'Real Sociable', 1, 2], ['Borussia Teeth', 'Inter Ya Nan', 0, 1], ['Real Sociable', 'Inter Ya Nan', 2, 2], ['Borussia Teeth', 'Athletico Lager', 1, 2]]
EXPECTED = expected_lines("001", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "001", TEAMS, MATCHES, POINTS)
