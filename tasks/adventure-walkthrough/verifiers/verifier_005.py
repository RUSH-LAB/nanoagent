"""Use case 005 of adventure-walkthrough: the ship game, saved mid-game: finish it and give a walkthrough from the save to its ending."""

from walkthrough import Case, right_workspace as right_workspace

# What the message says: any walkthrough to the good ending will do (not asked for the quickest).
CASE = Case("005", quickest=False)
EXPECTED = CASE.shortest()


def check(run):
    return CASE.check(run)
