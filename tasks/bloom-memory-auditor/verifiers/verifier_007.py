"""Use case 007 of bloom-memory-auditor: frontier.txt plus two actions the prompt names, one tried but failed and lost."""

from audit import audit, check_answer

# The frontier, plus the two actions the prompt names (one of them is already in the frontier).
EXPECTED = audit("007", extra=["p12:a0", "p22:a1"])


def check(run):
    return check_answer(run, EXPECTED)
