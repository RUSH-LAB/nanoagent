"""Verifier for secret-santa-matcher case 008: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Ngozi', 'Chidi', 'Ada', 'Emeka', 'Walt', 'Bev', 'Lou', 'Sean', 'Priya', 'Mark']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Ngozi', 'Chidi'), ('Ngozi', 'Ada'), ('Ngozi', 'Emeka'), ('Ngozi', 'Lou'), ('Chidi', 'Ngozi'), ('Chidi', 'Ada'), ('Chidi', 'Emeka'), ('Ada', 'Ngozi'), ('Ada', 'Chidi'), ('Ada', 'Emeka'), ('Ada', 'Sean'), ('Emeka', 'Ngozi'), ('Emeka', 'Chidi'), ('Emeka', 'Ada'), ('Emeka', 'Walt'), ('Walt', 'Bev'), ('Walt', 'Lou'), ('Bev', 'Walt'), ('Bev', 'Lou'), ('Bev', 'Ada'), ('Lou', 'Walt'), ('Lou', 'Bev'), ('Lou', 'Chidi'), ('Sean', 'Ada'), ('Sean', 'Walt'), ('Priya', 'Mark'), ('Mark', 'Priya')]
ONE_LOOP = True
# The message calls Walt "Grandpa Walt" and Bev "Grandma Bev" first: both are the names it gives.
ALIASES = {'Grandpa Walt': 'Walt', 'Grandma Bev': 'Bev'}
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED, ALIASES)
