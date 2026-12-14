"""Use case 008 of concept-trend-shift: ClinicalNLP, 2019-2020 against 2023-2024, the 5 concepts that grew, at least 10 papers (the default)."""

from trend import CASES, answer, check_answer

FOLDER = CASES / "files/008"
SETTINGS = ((2019, 2020), (2023, 2024), "grew", 5)
OPTIONS = {}
EXPECTED = answer(FOLDER, *SETTINGS, **OPTIONS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS, **OPTIONS)
