"""Use case 006 of gap-backtest: the ACL papers, cutoff 2020, growth 3; at least 10 papers, cosine 0.7, Jaccard 0.02."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/006"
SETTINGS = (2020, 10, '0.7', '0.02', 3)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
