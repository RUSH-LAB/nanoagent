"""Use case 005 of concept-trend-shift: CoNLL, 2019-2019 against 2022-2024, the 6 concepts that shrank, at least 5 papers."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/005"
SETTINGS = ((2019, 2019), (2022, 2024), "shrank", 6)
OPTIONS = {'fewest': 5}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
