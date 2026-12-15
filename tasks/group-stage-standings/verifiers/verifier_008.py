"""Use case 008 of group-stage-standings: a five-team group under uefa tiebreakers, after matchday 3: unequal numbers of matches played, and two teams level on points that had not yet met, so the overall goal difference ranks them whatever their later meeting says."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Maple Grove', 'Birchwood High', 'Cedar Heights', "St Dunstan's", 'Eastfield']
EXPECTED = answer("008", TEAMS, "uefa", 3)


def check(run):
    return check_answer(run, EXPECTED)
