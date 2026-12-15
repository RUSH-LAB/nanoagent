"""Use case 009 of concept-trend-shift: ArgMining, 2017-2019 against 2022-2024, the 5 concepts that shrank, at least 10 papers (the default)."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/009"
SETTINGS = ((2017, 2019), (2022, 2024), "shrank", 5)
OPTIONS = {}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
