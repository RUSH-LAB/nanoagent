"""Verifier for sportsbrief-budget case 009: everything fits: the budget is larger than all the snippets together (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 7, "The men's rowing eight won the Head of the Harbor for the first time since 1998."), (2, 6, 'Field hockey reached the conference final and lost 2-1 in overtime.'), (3, 5, 'Distance runner Tomas Reyes broke the school record in the 5,000 meters by four seconds.'), (4, 4, 'The new turf field opened in September.'), (5, 3, 'Former swim captain Dee Larkin was named an assistant coach.'), (6, 2, 'Homecoming drew the largest football crowd in a decade.')]
BUDGET = 150
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
