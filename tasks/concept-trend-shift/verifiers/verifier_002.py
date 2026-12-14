"""Use case 002 of concept-trend-shift: WASSA, 2021-2022 against 2023-2024, the 4 concepts that shrank, at least 5 papers."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/002"
SETTINGS = ((2021, 2022), (2023, 2024), "shrank", 4)
OPTIONS = {'fewest': 5}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
