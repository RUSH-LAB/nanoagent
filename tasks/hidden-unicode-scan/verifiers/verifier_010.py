"""Use case 010 of hidden-unicode-scan: multiple same-line and cross-line tag runs, ZWJ emoji, Greek vars vs homoglyphs."""

from hidden import answer, check_answer

NAME = "incident_postmortem.txt"
EXPECTED = answer("010", NAME)


def check(run):
    return check_answer(run, "010", NAME)
