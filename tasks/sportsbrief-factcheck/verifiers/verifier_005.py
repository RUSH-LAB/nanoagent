"""Use case 005 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "otters_wolves.csv"
GAME = {'home_team': 'Delta Otters', 'away_team': 'Ridge Wolves', 'home_score': 101, 'away_score': 95}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Dmitri Achebe', 'stat': 'minutes', 'comparator': 'exactly', 'value': 33}, {'subject_kind': 'team', 'subject': 'Ridge Wolves', 'stat': 'assists', 'comparator': 'at_least', 'value': 20}, {'subject_kind': 'player', 'subject': 'Jalen Petrov', 'stat': 'points', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'player', 'subject': 'Kwame Asante', 'stat': 'points', 'comparator': 'fewer_than', 'value': 19}]
EXPECTED = expected_lines("005", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "005", BOX, GAME, CLAIMS)
