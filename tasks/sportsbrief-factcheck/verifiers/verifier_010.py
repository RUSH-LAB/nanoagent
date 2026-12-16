"""Use case 010 of sportsbrief-factcheck: the attached box score is from another game, so no claim has a number in it."""

from factcheck import check_claims, expected_lines

BOX = "box_score.json"
GAME = None
CLAIMS = [{'subject_kind': 'player', 'subject': 'Rosa Quintero', 'stat': 'points', 'comparator': 'exactly', 'value': 31}, {'subject_kind': 'team', 'subject': 'Delta Otters', 'stat': 'points', 'comparator': 'more_than', 'value': 100}, {'subject_kind': 'player', 'subject': 'Dmitri Achebe', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'team', 'subject': 'Ridge Wolves', 'stat': 'points', 'comparator': 'fewer_than', 'value': 100}]
EXPECTED = expected_lines("010", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "010", BOX, GAME, CLAIMS)
