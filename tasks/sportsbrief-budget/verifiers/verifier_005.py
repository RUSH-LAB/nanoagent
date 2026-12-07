"""Verifier for sportsbrief-budget case 005: the best selection of these snippets within 18 words (brief.py)."""

from brief import answer, check_answer

# (id, importance, text), as the message gives them
SNIPPETS = [('s01', 10, 'Herons coach Dana Whitfield resigned on Sunday night after six seasons and two league titles.'), ('s02', 9, 'Okafor scored 40 as the Lynx won their ninth straight.'), ('s03', 5, 'Foxes guard Teo Lindqvist is out with flu.'), ('s04', 5, 'Bison fans voted Luca Marsh rookie of the month.'), ('s05', 2, 'Tickets go on sale Friday.')]
BUDGET = 18
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
