"""Use case 001 of gap-backtest: cutoff 2019, growth 5; at least 20 papers, cosine 0.7, Jaccard 0.01."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/001"
SETTINGS = (2019, 20, '0.7', '0.01', 5)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
