"""Use case 006 of sportsbrief-factcheck: two sisters on one team, a player with a line of zeros and an injured player with no line."""

from factcheck import check_claims, expected_lines

BOX = "owls_mariners_box.csv"
GAME = {'home_team': 'Ridgemont Owls', 'away_team': 'Coastal Tech Mariners', 'home_score': 68, 'away_score': 61}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Amara Okonkwo', 'stat': 'points', 'comparator': 'exactly', 'value': 17}, {'subject_kind': 'player', 'subject': 'Nneka Okonkwo', 'stat': 'points', 'comparator': 'exactly', 'value': 17}, {'subject_kind': 'player', 'subject': 'Delaney Brooks', 'stat': 'rebounds', 'comparator': 'at_least', 'value': 10}, {'subject_kind': 'player', 'subject': 'Renee Achebe', 'stat': 'points', 'comparator': 'more_than', 'value': 21}, {'subject_kind': 'player', 'subject': 'Dana Whitfield', 'stat': 'points', 'comparator': 'exactly', 'value': 12}, {'subject_kind': 'player', 'subject': 'Paige Morrow', 'stat': 'minutes', 'comparator': 'fewer_than', 'value': 5}, {'subject_kind': 'player', 'subject': 'Paige Morrow', 'stat': 'points', 'comparator': 'at_least', 'value': 2}, {'subject_kind': 'player', 'subject': 'Kaya Whitehorse', 'stat': 'assists', 'comparator': 'exactly', 'value': 7}, {'subject_kind': 'team', 'subject': 'Coastal Tech Mariners', 'stat': 'points', 'comparator': 'at_most', 'value': 61}, {'subject_kind': 'team', 'subject': 'Ridgemont Owls', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 40}]
EXPECTED = expected_lines("006", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "006", BOX, GAME, CLAIMS)
