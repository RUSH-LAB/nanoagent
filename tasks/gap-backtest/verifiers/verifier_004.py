"""Use case 004 of gap-backtest: cutoff 2019, nothing grows enough; at least 10 papers, cosine 0.8, Jaccard 0.02."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/004"
SETTINGS = (2019, 10, '0.8', '0.02', 10)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
