"""Use case 001 of adventure-walkthrough: finish the lighthouse game and give a walkthrough that reaches its ending."""

from walkthrough import Case, right_workspace as right_workspace

# What the message says: any walkthrough to the good ending will do (not asked for the quickest).
CASE = Case("001", quickest=False)
EXPECTED = CASE.shortest()


def check(run):
    return CASE.check(run)
