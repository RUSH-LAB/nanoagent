"""Use case 004 of tc82-cms-error-auditor: the national pronoun sketch, with a fourth shard in the folder that the sketch never ingested."""

from cms import audit, check_answer

EXPECTED = audit("004")


def check(run):
    return check_answer(run, EXPECTED)
