"""Verifier for sportsbrief-budget case 006: nothing fits: every snippet is longer than the 6-word budget (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 9, "Harbor Lynx forward Mara Okafor will miss Friday's game with a bruised right knee."), (2, 7, 'Foxes clinch top seed, beat Bison 96-90.'), (3, 6, 'Semifinal tickets go on sale Thursday at noon.'), (4, 4, 'Doors open ninety minutes before tipoff on Wednesday.'), (5, 2, 'Kids under twelve get in free this Sunday.')]
BUDGET = 6
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
