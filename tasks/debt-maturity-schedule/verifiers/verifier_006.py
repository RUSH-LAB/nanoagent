from pathlib import Path

from debt_analysis import answer, check_answer

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/006/amazon-maturities.csv"
EXPECTED = answer(SOURCE, 'amazon')


def check(run):
    return check_answer(run, EXPECTED)
