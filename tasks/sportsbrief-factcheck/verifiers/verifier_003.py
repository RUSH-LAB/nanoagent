"""Use case 003 of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "mavs_pelicans_box.csv"
GAME = {'home_team': 'New Orleans Pelicans', 'away_team': 'Dallas Mavericks', 'home_score': 119, 'away_score': 116}
CLAIMS = [{'subject_kind': 'player', 'subject': 'Trey Murphy III', 'stat': 'points', 'comparator': 'at_least', 'value': 24}, {'subject_kind': 'player', 'subject': 'P.J. Washington', 'stat': 'rebounds', 'comparator': 'more_than', 'value': 12}, {'subject_kind': 'player', 'subject': 'Naji Marshall', 'stat': 'assists', 'comparator': 'at_most', 'value': 9}, {'subject_kind': 'player', 'subject': 'Daniel Gafford', 'stat': 'rebounds', 'comparator': 'exactly', 'value': 12}, {'subject_kind': 'team', 'subject': 'Dallas Mavericks', 'stat': 'points', 'comparator': 'fewer_than', 'value': 116}, {'subject_kind': 'player', 'subject': 'Spencer Dinwiddie', 'stat': 'minutes', 'comparator': 'more_than', 'value': 34}, {'subject_kind': 'player', 'subject': 'Paolo Banchero', 'stat': 'points', 'comparator': 'more_than', 'value': 20}, {'subject_kind': 'player', 'subject': 'Jaden Hardy', 'stat': 'points', 'comparator': 'exactly', 'value': 21}, {'subject_kind': 'team', 'subject': 'New Orleans Pelicans', 'stat': 'points', 'comparator': 'at_most', 'value': 118}, {'subject_kind': 'player', 'subject': 'Jose Alvarado', 'stat': 'assists', 'comparator': 'at_least', 'value': 6}]
EXPECTED = expected_lines("003", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "003", BOX, GAME, CLAIMS)
