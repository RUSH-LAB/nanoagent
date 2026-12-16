from pathlib import Path

from debt_analysis import answer, check_answer

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/008/gs-maturities.csv"
EXPECTED = answer(SOURCE, 'gs')


def check(run):
    return check_answer(run, EXPECTED)
