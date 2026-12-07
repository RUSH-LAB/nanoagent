"""Use case 005 of zl166-league-tiebreak-auditor: the league's results in the message, 3/2/1 points."""

from league import check_table, expected_lines

TEAMS = ['Cobras', 'Jets', 'Orcas', 'Pumas', 'Vipers', 'Wolves']
POINTS = (3, 2, 1)
MATCHES = [['Cobras', 'Vipers', 0, 3], ['Wolves', 'Orcas', 2, 2], ['Wolves', 'Pumas', 4, 1], ['Pumas', 'Cobras', 1, 3], ['Jets', 'Vipers', 2, 0], ['Orcas', 'Vipers', 1, 1], ['Cobras', 'Jets', 0, 1], ['Orcas', 'Pumas', 0, 3], ['Wolves', 'Vipers', 2, 1], ['Cobras', 'Orcas', 1, 3], ['Cobras', 'Wolves', 1, 0], ['Pumas', 'Vipers', 2, 1]]
EXPECTED = expected_lines("005", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "005", TEAMS, MATCHES, POINTS)
