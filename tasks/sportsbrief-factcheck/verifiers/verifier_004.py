"""Use case 004 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "box_score.csv"
GAME = {'home_team': 'Toronto Raptors', 'away_team': 'Boston Celtics', 'home_score': 110, 'away_score': 97}
CLAIMS = [{'subject_kind': 'team', 'subject': 'Boston Celtics', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 40}, {'subject_kind': 'team', 'subject': 'Atlanta Hawks', 'stat': 'points', 'comparator': 'fewer_than', 'value': 100}, {'subject_kind': 'player', 'subject': 'Scottie Barnes', 'stat': 'assists', 'comparator': 'more_than', 'value': 8}, {'subject_kind': 'player', 'subject': 'Davion Mitchell', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 26}, {'subject_kind': 'team', 'subject': 'Toronto Raptors', 'stat': 'points', 'comparator': 'at_most', 'value': 110}]
EXPECTED = expected_lines("004", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "004", BOX, GAME, CLAIMS)
