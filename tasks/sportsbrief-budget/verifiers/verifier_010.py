"""Verifier for sportsbrief-budget case 010: fourteen snippets within 80 words, where picking by importance or by importance per word both miss the best selection (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = [(1, 10, 'The Harbor Lynx beat the Summit Foxes 98-95 in overtime on Wednesday to take a 1-0 lead in the semifinal series.'), (2, 9, 'Lynx vs. Foxes, Game 2: 7:30 p.m. Friday at Harbor Arena.'), (3, 8, 'Mara Okafor scored 34 points on a bruised knee & grabbed 12 rebounds.'), (4, 8, 'The Canyon Hawks stunned the Lakeside Cranes 88-86 on a buzzer-beater by Dev Anand.'), (5, 7, 'Cranes center Noor Halvorsen is questionable for Game 2 with a sore back.'), (6, 6, 'The league suspended Foxes guard Teo Lindqvist one game for leaving the bench during a scuffle.'), (7, 6, 'Finals tickets go on sale Monday at 10 a.m., from $18.'), (8, 5, 'Prairie Bison coach Ines Varga agreed to a two-year contract extension.'), (9, 5, "Rosa Quintero of the Otters was voted the league's most improved player."), (10, 4, 'The Ridge Wolves hold the No. 1 pick in the December draft.'), (11, 4, 'Bayou Herons guard Jalen Petrov had wrist surgery and should be ready for training camp.'), (12, 3, 'The league will add a ninth team, in Gulf City, for the 2028 season.'), (13, 2, 'Lynx — Foxes Game 1 drew 7,214, a playoff record.'), (14, 2, 'The all-league teams will be announced Tuesday.')]
BUDGET = 80
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
