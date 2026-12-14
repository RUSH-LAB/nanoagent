"""Use case 010 of concept-trend-shift: *SEM, 2017-2019 against 2020-2022, the 4 concepts that grew, at least 5 papers."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/010"
SETTINGS = ((2017, 2019), (2020, 2022), "grew", 4)
OPTIONS = {'fewest': 5}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
