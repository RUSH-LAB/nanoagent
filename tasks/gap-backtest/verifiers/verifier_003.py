"""Use case 003 of gap-backtest: cutoff at the last year; at least 20 papers, cosine 0.8, Jaccard 0.01."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/003"
SETTINGS = (2024, 20, '0.8', '0.01', 3)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
