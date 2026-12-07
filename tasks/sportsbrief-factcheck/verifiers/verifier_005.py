"""Use case 005 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "pelicans_mavs.csv"
GAME = {'home_team': 'New Orleans Pelicans', 'away_team': 'Dallas Mavericks', 'home_score': 119, 'away_score': 116}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Javonte Green', 'stat': 'minutes', 'comparator': 'exactly', 'value': 27}, {'subject_kind': 'team', 'subject': 'Dallas Mavericks', 'stat': 'assists', 'comparator': 'at_least', 'value': 20}, {'subject_kind': 'player', 'subject': 'Jayson Tatum', 'stat': 'points', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'player', 'subject': 'Klay Thompson', 'stat': 'points', 'comparator': 'fewer_than', 'value': 12}]
EXPECTED = expected_lines("005", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "005", BOX, GAME, CLAIMS)
