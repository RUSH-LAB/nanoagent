"""Verifier for secret-santa-matcher case 010: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

# Felix is out this year, so he is not in the group, and last year's draws to and from him rule out nothing.
PEOPLE = ['Hattie', 'Rob', 'Nora', 'Imani', 'Seb', 'Carla', 'Jules']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Hattie', 'Rob'), ('Hattie', 'Seb'), ('Rob', 'Hattie'), ('Rob', 'Nora'), ('Imani', 'Seb'), ('Imani', 'Carla'), ('Seb', 'Imani'), ('Seb', 'Carla'), ('Seb', 'Rob'), ('Carla', 'Imani'), ('Carla', 'Seb'), ('Carla', 'Jules'), ('Jules', 'Hattie')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
