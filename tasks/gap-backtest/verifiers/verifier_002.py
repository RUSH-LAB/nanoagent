"""Use case 002 of gap-backtest: cutoff 2020, growth 6; at least 20 papers, cosine 0.8, Jaccard 0.01."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/002"
SETTINGS = (2020, 20, '0.8', '0.01', 6)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
