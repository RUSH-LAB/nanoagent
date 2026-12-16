"""Use case 001 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "raptors_celtics_box.csv"
GAME = {'home_team': 'Toronto Raptors', 'away_team': 'Boston Celtics', 'home_score': 110, 'away_score': 97}
CLAIMS = [{'subject_kind': 'player', 'subject': 'RJ Barrett', 'stat': 'points', 'comparator': 'exactly', 'value': 22}, {'subject_kind': 'player', 'subject': 'RJ Barrett', 'stat': 'points', 'comparator': 'more_than', 'value': 22}, {'subject_kind': 'player', 'subject': 'Scottie Barnes', 'stat': 'assists', 'comparator': 'exactly', 'value': 9}, {'subject_kind': 'player', 'subject': 'Jakob Poeltl', 'stat': 'rebounds', 'comparator': 'fewer_than', 'value': 10}, {'subject_kind': 'team', 'subject': 'Boston Celtics', 'stat': 'points', 'comparator': 'fewer_than', 'value': 100}, {'subject_kind': 'player', 'subject': 'Jayson Tatum', 'stat': 'minutes', 'comparator': 'more_than', 'value': 30}, {'subject_kind': 'player', 'subject': 'Dejounte Murray', 'stat': 'points', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'player', 'subject': 'Chris Boucher', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 10}, {'subject_kind': 'team', 'subject': 'Toronto Raptors', 'stat': 'points', 'comparator': 'exactly', 'value': 110}, {'subject_kind': 'player', 'subject': 'Ochai Agbaji', 'stat': 'assists', 'comparator': 'at_most', 'value': 1}]
EXPECTED = expected_lines("001", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "001", BOX, GAME, CLAIMS)
