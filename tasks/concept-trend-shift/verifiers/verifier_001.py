"""Use case 001 of concept-trend-shift: BEA, 2017-2018 against 2019-2020, the 4 concepts that grew, at least 6 papers."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/001"
SETTINGS = ((2017, 2018), (2019, 2020), "grew", 4)
OPTIONS = {'fewest': 6}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
