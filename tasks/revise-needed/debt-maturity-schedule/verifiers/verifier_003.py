from pathlib import Path

from debt_schedule import answer_lines, grade

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/003/disney-maturities.csv"
EXPECTED = answer_lines(SOURCE, 'disney', ['Borrowings', 'Interest'])


def check(run):
    return grade(run, EXPECTED)
