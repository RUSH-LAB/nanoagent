"""Use case 007 of sportsbrief-factcheck: a recap that swaps the two teams' scores, checked against a stats-feed export that holds the final score."""

from factcheck import check_claims, expected_lines

BOX = "cranes_hawks.json"
GAME = None
CLAIMS = [{'subject_kind': 'team', 'subject': 'Canyon Hawks', 'stat': 'points', 'comparator': 'exactly', 'value': 91}, {'subject_kind': 'team', 'subject': 'Lakeside Cranes', 'stat': 'points', 'comparator': 'exactly', 'value': 84}, {'subject_kind': 'team', 'subject': 'Lakeside Cranes', 'stat': 'points', 'comparator': 'more_than', 'value': 90}, {'subject_kind': 'team', 'subject': 'Canyon Hawks', 'stat': 'points', 'comparator': 'fewer_than', 'value': 85}, {'subject_kind': 'team', 'subject': 'Harbor Lynx', 'stat': 'points', 'comparator': 'at_least', 'value': 80}, {'subject_kind': 'team', 'subject': 'Canyon Hawks', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 40}, {'subject_kind': 'player', 'subject': 'Noor Halvorsen', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 14}, {'subject_kind': 'player', 'subject': 'Dev Anand', 'stat': 'assists', 'comparator': 'at_most', 'value': 6}]
EXPECTED = expected_lines("007", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "007", BOX, GAME, CLAIMS)
