"""Use case 010 of gap-backtest: the COLING papers, cutoff 2019, growth 2; at least 6 papers, cosine 0.7, Jaccard 0."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/010"
SETTINGS = (2019, 6, '0.7', '0', 2)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
