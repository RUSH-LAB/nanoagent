"""Use case 003 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "otters_wolves_box.csv"
GAME = {'home_team': 'Delta Otters', 'away_team': 'Ridge Wolves', 'home_score': 101, 'away_score': 95}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Hugo Bastien', 'stat': 'points', 'comparator': 'at_least', 'value': 24}, {'subject_kind': 'player', 'subject': 'Dmitri Achebe', 'stat': 'rebounds', 'comparator': 'more_than', 'value': 12}, {'subject_kind': 'player', 'subject': 'Rosa Quintero', 'stat': 'assists', 'comparator': 'at_most', 'value': 6}, {'subject_kind': 'player', 'subject': 'Amara Ekwueme', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 12}, {'subject_kind': 'team', 'subject': 'Ridge Wolves', 'stat': 'points', 'comparator': 'fewer_than', 'value': 95}, {'subject_kind': 'player', 'subject': 'Tomas Ilunga', 'stat': 'minutes', 'comparator': 'more_than', 'value': 34}, {'subject_kind': 'player', 'subject': 'Teo Lindqvist', 'stat': 'points', 'comparator': 'more_than', 'value': 20}, {'subject_kind': 'player', 'subject': 'Priya Castellanos', 'stat': 'points', 'comparator': 'exactly', 'value': 18}, {'subject_kind': 'team', 'subject': 'Delta Otters', 'stat': 'points', 'comparator': 'at_most', 'value': 100}, {'subject_kind': 'player', 'subject': 'Lior Haddad', 'stat': 'assists', 'comparator': 'at_least', 'value': 4}]
EXPECTED = expected_lines("003", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "003", BOX, GAME, CLAIMS)
