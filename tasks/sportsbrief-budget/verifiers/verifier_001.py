"""Verifier for sportsbrief-budget case 001: the best selection of these snippets within 60 words (brief.py)."""

from brief import answer, check_answer

# (id, importance, text), as the weekend_candidates.csv gives them
SNIPPETS = [('s01', 8, 'Harbor Lynx 103, Lakeside Cranes 97: Okafor 28 points.'), ('s02', 8, 'Bayou Herons 95, Delta Otters 90: Herons move into a tie for first place with the Lynx.'), ('s03', 7, "Summit Foxes 91, Prairie Bison 88: Lindqvist 26 points, the Foxes' fourth straight win."), ('s04', 5, "Ridge Wolves 99, Canyon Hawks 96: the Wolves' second win of the season."), ('s05', 9, "Bayou Herons at Harbor Lynx on Saturday was postponed by the storm; the league will announce a new date on Monday, and the teams' head-to-head record stays 1-1 until then."), ('s06', 6, 'Rosa Quintero is listed as available for Sunday after missing two games with a sore ankle.'), ('s07', 4, 'Delta Otters 100, Lakeside Cranes 94 in the rescheduled game.'), ('s08', 3, 'Teo Lindqvist was fined for a late technical foul on Friday.'), ('s09', 1, "The league's annual fan vote opens Monday."), ('s10', 6, "Mara Okafor is listed as available for Saturday's game after a week with a bruised knee that kept her out of two games and limited her to 22 minutes on Wednesday.")]
BUDGET = 60
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
