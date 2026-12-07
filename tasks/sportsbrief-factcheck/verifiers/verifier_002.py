"""Use case 002 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "hornets_magic.json"
GAME = None
CLAIMS = [{'subject_kind': 'player', 'subject': 'Paolo Banchero', 'stat': 'points', 'comparator': 'more_than', 'value': 20}, {'subject_kind': 'player', 'subject': 'Paolo Banchero', 'stat': 'assists', 'comparator': 'at_least', 'value': 7}, {'subject_kind': 'player', 'subject': 'Taj Gibson', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 12}, {'subject_kind': 'team', 'subject': 'Charlotte Hornets', 'stat': 'points', 'comparator': 'exactly', 'value': 86}, {'subject_kind': 'team', 'subject': 'Charlotte Hornets', 'stat': 'points', 'comparator': 'more_than', 'value': 86}, {'subject_kind': 'player', 'subject': 'Elfrid Payton', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 32}, {'subject_kind': 'player', 'subject': 'RJ Barrett', 'stat': 'points', 'comparator': 'at_least', 'value': 20}, {'subject_kind': 'player', 'subject': 'Anthony Black', 'stat': 'points', 'comparator': 'at_most', 'value': 18}, {'subject_kind': 'player', 'subject': 'Franz Wagner', 'stat': 'minutes', 'comparator': 'exactly', 'value': 32}, {'subject_kind': 'team', 'subject': 'Orlando Magic', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 30}]
EXPECTED = expected_lines("002", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "002", BOX, GAME, CLAIMS)
