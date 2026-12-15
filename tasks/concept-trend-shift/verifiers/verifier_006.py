"""Use case 006 of concept-trend-shift: EAMT, 2020-2022 against 2023-2024, the 6 concepts that shrank, at least 5 papers."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/006"
SETTINGS = ((2020, 2022), (2023, 2024), "shrank", 6)
OPTIONS = {'fewest': 5}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
