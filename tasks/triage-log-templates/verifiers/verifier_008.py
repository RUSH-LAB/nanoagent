"""Verifier for triage-log-templates case 008: the shop.log the person attached, two errors tie on growth, decided by text order (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("008", "shop.log")


def check(run):
    return check_answer(run, EXPECTED)
