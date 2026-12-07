"""Verifier for sportsbrief-budget case 005: the best selection of these snippets within 18 words (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 10, 'Herons coach Dana Whitfield resigned on Sunday night after six seasons and two league titles.'), (2, 9, 'Okafor scored 40 as the Lynx won their ninth straight.'), (3, 5, 'Foxes guard Teo Lindqvist is out with flu.'), (4, 5, 'Bison fans voted Luca Marsh rookie of the month.'), (5, 2, 'Tickets go on sale Friday.')]
BUDGET = 18
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
