"""Use case 002 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "foxes_bison.json"
GAME = None
CLAIMS = [{'subject_kind': 'player', 'subject': 'Teo Lindqvist', 'stat': 'points', 'comparator': 'more_than', 'value': 20}, {'subject_kind': 'player', 'subject': 'Teo Lindqvist', 'stat': 'assists', 'comparator': 'at_least', 'value': 7}, {'subject_kind': 'player', 'subject': 'Marcus Delgado', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 10}, {'subject_kind': 'team', 'subject': 'Prairie Bison', 'stat': 'points', 'comparator': 'at_least', 'value': 80}, {'subject_kind': 'team', 'subject': 'Prairie Bison', 'stat': 'points', 'comparator': 'more_than', 'value': 80}, {'subject_kind': 'player', 'subject': 'Luca Marsh', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 30}, {'subject_kind': 'player', 'subject': 'Mara Okafor', 'stat': 'points', 'comparator': 'at_least', 'value': 20}, {'subject_kind': 'player', 'subject': 'Nico Fontaine', 'stat': 'points', 'comparator': 'at_most', 'value': 18}, {'subject_kind': 'player', 'subject': 'Hana Sato', 'stat': 'minutes', 'comparator': 'exactly', 'value': 30}, {'subject_kind': 'team', 'subject': 'Summit Foxes', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 30}]
EXPECTED = expected_lines("002", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "002", BOX, GAME, CLAIMS)
