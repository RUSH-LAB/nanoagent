"""Verifier for sportsbrief-budget case 008: two selections tie on importance and on words, and the smaller item numbers win (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 3, 'Basketball tryouts start Monday after school, main gym.'), (2, 6, 'Girls soccer beat Central 2-1 on Tuesday and plays for the district title Friday at home.'), (3, 4, 'Winter sports physicals are due to the athletic office Friday.'), (4, 4, 'The swim team opens its season at home against Jefferson on Thursday.'), (5, 5, 'Boys cross country finished third at the county meet, its best finish since 2017.'), (6, 2, 'The pep band needs two more trumpets for Friday.'), (7, 1, 'Spirit wear orders close on Wednesday.')]
BUDGET = 30
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
