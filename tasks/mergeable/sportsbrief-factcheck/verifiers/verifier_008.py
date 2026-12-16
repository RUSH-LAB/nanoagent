"""Use case 008 of sportsbrief-factcheck: every way the skill words a comparison, each with the number exactly on the line."""

from factcheck import check_claims, expected_lines

BOX = "jefferson_central.csv"
GAME = {'home_team': 'Jefferson Patriots', 'away_team': 'Central Cougars', 'home_score': 58, 'away_score': 55}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Marcus Bell', 'stat': 'points', 'comparator': 'at_least', 'value': 19}, {'subject_kind': 'player', 'subject': 'Darius Cole', 'stat': 'points', 'comparator': 'at_least', 'value': 22}, {'subject_kind': 'player', 'subject': 'Tyrese Odom', 'stat': 'points', 'comparator': 'at_least', 'value': 12}, {'subject_kind': 'player', 'subject': 'Tyrese Odom', 'stat': 'rebounds', 'comparator': 'more_than', 'value': 9}, {'subject_kind': 'player', 'subject': 'Kofi Mensah', 'stat': 'rebounds', 'comparator': 'more_than', 'value': 10}, {'subject_kind': 'player', 'subject': 'Eli Navarro', 'stat': 'assists', 'comparator': 'more_than', 'value': 7}, {'subject_kind': 'player', 'subject': 'Luis Ortega', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 8}, {'subject_kind': 'player', 'subject': 'Sam Whitaker', 'stat': 'assists', 'comparator': 'exactly', 'value': 5}, {'subject_kind': 'player', 'subject': 'Dominic Reyes', 'stat': 'points', 'comparator': 'at_most', 'value': 8}, {'subject_kind': 'player', 'subject': 'Ben Arroyo', 'stat': 'points', 'comparator': 'at_most', 'value': 7}, {'subject_kind': 'player', 'subject': 'Caleb Stroud', 'stat': 'minutes', 'comparator': 'at_most', 'value': 22}, {'subject_kind': 'team', 'subject': 'Central Cougars', 'stat': 'points', 'comparator': 'at_most', 'value': 55}, {'subject_kind': 'player', 'subject': 'Jaylen Price', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 16}, {'subject_kind': 'player', 'subject': 'Andre Tillman', 'stat': 'points', 'comparator': 'fewer_than', 'value': 2}, {'subject_kind': 'team', 'subject': 'Jefferson Patriots', 'stat': 'points', 'comparator': 'fewer_than', 'value': 58}]
EXPECTED = expected_lines("008", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "008", BOX, GAME, CLAIMS)
