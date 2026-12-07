"""Use case 004 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "box_score.csv"
GAME = {'home_team': 'Harbor Lynx', 'away_team': 'Bayou Herons', 'home_score': 104, 'away_score': 97}
CLAIMS = [{'subject_kind': 'team', 'subject': 'Bayou Herons', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 30}, {'subject_kind': 'team', 'subject': 'Canyon Hawks', 'stat': 'points', 'comparator': 'fewer_than', 'value': 100}, {'subject_kind': 'player', 'subject': 'Celeste Varga', 'stat': 'assists', 'comparator': 'more_than', 'value': 7}, {'subject_kind': 'player', 'subject': 'Imani Laurent', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 27}, {'subject_kind': 'team', 'subject': 'Harbor Lynx', 'stat': 'points', 'comparator': 'at_most', 'value': 104}]
EXPECTED = expected_lines("004", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "004", BOX, GAME, CLAIMS)
