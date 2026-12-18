"""Use case 006 of adventure-walkthrough: the observatory game: finish it and give the quickest walkthrough to its ending."""

from walkthrough import Case, right_workspace as right_workspace

# What the message says: the person asks for the quickest way.
CASE = Case("006", quickest=True)
EXPECTED = CASE.shortest()


def check(run):
    return CASE.check(run)
