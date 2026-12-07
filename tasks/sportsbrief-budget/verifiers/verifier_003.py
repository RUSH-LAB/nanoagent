"""Verifier for sportsbrief-budget case 003: the best selection of these snippets within 18 words (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 9, 'The Bayou Herons beat the Prairie Bison 110-106 in overtime on Tuesday. Jalen Petrov missed a jumper at the buzzer that would have won it for the Bison in regulation.'), (2, 6, "Harbor Lynx forward Mara Okafor left Monday's loss in the third quarter with a bruised right knee and is day-to-day."), (3, 6, 'Summit Foxes clinched the top seed with a 96-90 win over the Harbor Lynx, closing the game on a 12-2 run.'), (4, 5, 'Delta Otters beat the Ridge Wolves 101-95 as Rosa Quintero returned from her ankle injury to score 22 points.')]
BUDGET = 18
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
