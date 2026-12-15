"""Use case 007 of gap-backtest: the EMNLP papers, cutoff 2020, growth 5; at least 5 papers, cosine 0.75, Jaccard 0.02."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/007"
SETTINGS = (2020, 5, '0.75', '0.02', 5)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
