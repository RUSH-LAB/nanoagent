from pathlib import Path

from debt_analysis import answer, check_answer

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/010/citibank-maturities.csv"
EXPECTED = answer(SOURCE, 'citibank')


def check(run):
    return check_answer(run, EXPECTED)
