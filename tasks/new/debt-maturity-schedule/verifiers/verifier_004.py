from pathlib import Path

from debt_schedule import answer_lines, grade

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/004/fedex-maturities.csv"
EXPECTED = answer_lines(SOURCE, 'fedex', ['Principal', 'Adjustment', 'Carrying amount'])


def check(run):
    return grade(run, EXPECTED)
