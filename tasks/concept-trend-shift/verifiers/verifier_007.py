"""Use case 007 of concept-trend-shift: BioNLP, 2017-2019 against 2021-2021, the 4 concepts that shrank, at least 10 papers (the default)."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/007"
SETTINGS = ((2017, 2019), (2021, 2021), "shrank", 4)
OPTIONS = {}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
