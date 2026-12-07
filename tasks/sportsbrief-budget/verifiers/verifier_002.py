"""Verifier for sportsbrief-budget case 002: the best selection of these snippets within 40 words (brief.py)."""

from brief import answer, check_answer

# (id, importance, text), as the morning_snippets.json gives them
SNIPPETS = [('s01', 10, 'The Harbor Lynx beat the Bayou Herons 104-97 on opening night behind 31 points from Mara Okafor, who also grabbed 9 rebounds and hit the go-ahead jumper with 48 seconds left.'), ('s02', 7, 'Summit Foxes beat the Prairie Bison 88-80 as Teo Lindqvist scored 24 points and hit four three-pointers after halftime.'), ('s03', 7, 'Delta Otters guard Rosa Quintero is questionable for Friday with a sore left ankle, the team said on Wednesday.'), ('s04', 4, 'The Ridge Wolves signed center Dmitri Achebe to a two-year contract.'), ('s05', 6, 'Lakeside Cranes forward Noor Halvorsen was named player of the week after averaging 24 points and 13 rebounds over three wins.'), ('s06', 3, 'Ticket sales for the Canyon Hawks home opener passed 9,000 on Tuesday, the club said.'), ('s07', 5, 'Prairie Bison coach Ines Varga said rookie guard Luca Marsh will start on Friday after a 0-3 start.'), ('s08', 2, 'The league will test a 14-second shot clock reset in preseason games next year.'), ('s09', 8, 'Canyon Hawks traded forward Kofi Brennan to the Lakeside Cranes for two future second-round picks, both clubs confirmed on Tuesday afternoon.')]
BUDGET = 40
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
