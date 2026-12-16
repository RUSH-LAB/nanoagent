"""Use case 004 of zl166-league-tiebreak-auditor: the league's results (the attached export), 3/1/0 points."""

from league import check_table, expected_lines

TEAMS = ['Ashford', 'Brookvale', 'Castleton', 'Denby', 'Elmwood', 'Fairfield', 'Glenmore']
POINTS = (3, 1, 0)
MATCHES = None  # read from the attached export
EXPECTED = expected_lines("004", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "004", TEAMS, MATCHES, POINTS)
