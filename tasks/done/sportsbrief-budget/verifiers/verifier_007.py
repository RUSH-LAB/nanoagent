"""Verifier for sportsbrief-budget case 007: three selections reach the most importance, and the one with the fewest words wins (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 8, "The women's first team swept Riverside 3-0 on Saturday and moved up to second place in the league table."), (2, 6, "Setter Hana Sato was named the league's player of the week after 41 assists in the Riverside match."), (3, 6, 'The under-18 boys qualified for regional finals.'), (4, 5, "Thursday's practice moves to the high school gym because of floor repairs at the club."), (5, 4, 'Spring beach league registration opens Monday.'), (6, 3, 'New club hoodies arrive Friday.'), (7, 3, 'Thanks to the Okafor family for running the snack bar at every home match.')]
BUDGET = 30
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
