"""Use case 004 of bloom-memory-auditor: four actions the prompt names."""

from audit import audit, check_answer

# The four actions the prompt asks about.
EXPECTED = audit("004", ["p01:a2", "p08:a0", "p16:a2", "p19:a3"])


def check(run):
    return check_answer(run, EXPECTED)
