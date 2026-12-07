"""Use case 001 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "lynx_herons_box.csv"
GAME = {'home_team': 'Harbor Lynx', 'away_team': 'Bayou Herons', 'home_score': 104, 'away_score': 97}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Mara Okafor', 'stat': 'points', 'comparator': 'at_least', 'value': 31}, {'subject_kind': 'player', 'subject': 'Mara Okafor', 'stat': 'points', 'comparator': 'more_than', 'value': 31}, {'subject_kind': 'player', 'subject': 'Elias Tanaka', 'stat': 'assists', 'comparator': 'exactly', 'value': 7}, {'subject_kind': 'player', 'subject': 'Sam Oduya', 'stat': 'rebounds', 'comparator': 'at_most', 'value': 10}, {'subject_kind': 'team', 'subject': 'Bayou Herons', 'stat': 'points', 'comparator': 'fewer_than', 'value': 100}, {'subject_kind': 'player', 'subject': 'Theo Abara', 'stat': 'minutes', 'comparator': 'more_than', 'value': 30}, {'subject_kind': 'player', 'subject': 'Rosa Quintero', 'stat': 'points', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'player', 'subject': 'Nikolai Oyelaran', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 11}, {'subject_kind': 'team', 'subject': 'Harbor Lynx', 'stat': 'points', 'comparator': 'exactly', 'value': 104}, {'subject_kind': 'player', 'subject': 'Kira Holmgren', 'stat': 'assists', 'comparator': 'fewer_than', 'value': 2}]
EXPECTED = expected_lines("001", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "001", BOX, GAME, CLAIMS)
