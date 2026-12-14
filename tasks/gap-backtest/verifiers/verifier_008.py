"""Use case 008 of gap-backtest: the workshops papers, cutoff 2019, growth 10; at least 6 papers, cosine 0.75, Jaccard 0.01."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/008"
SETTINGS = (2019, 6, '0.75', '0.01', 10)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
