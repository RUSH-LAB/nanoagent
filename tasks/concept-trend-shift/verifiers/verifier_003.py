"""Use case 003 of concept-trend-shift: WMT, 2018-2018 against 2019-2020, the 5 concepts that grew, at least 10 papers (the default)."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/003"
SETTINGS = ((2018, 2018), (2019, 2020), "grew", 5)
OPTIONS = {}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
