"""Use case 009 of gap-backtest: the workshops papers, cutoff 2019, growth 5; at least 18 papers, cosine 0.7, Jaccard 0.025."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/009"
SETTINGS = (2019, 18, '0.7', '0.025', 5)
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
