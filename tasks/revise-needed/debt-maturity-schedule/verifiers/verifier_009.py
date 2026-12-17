from pathlib import Path

from debt_analysis import answer, check_answer

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/009/microsoft-maturities.csv"
EXPECTED = answer(SOURCE, 'microsoft')


def check(run):
    return check_answer(run, EXPECTED)
