"""Use case 005 of gap-backtest: cutoff 2018, every gap grows; at least 20 papers, cosine 0.7, Jaccard 0.02."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/005"
SETTINGS = (2018, 20, '0.7', '0.02', 3)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
