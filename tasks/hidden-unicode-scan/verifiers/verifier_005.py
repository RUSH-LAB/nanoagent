"""Use case 005 of hidden-unicode-scan: characters outside the BMP before a finding, so UTF-16 columns differ, and an emoji ZWJ sequence."""

from hidden import answer, check_answer

NAME = "team_update.txt"
EXPECTED = answer("005", NAME)


def check(run):
    return check_answer(run, "005", NAME)
