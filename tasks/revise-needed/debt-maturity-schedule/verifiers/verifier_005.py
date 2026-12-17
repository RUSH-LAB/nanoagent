from pathlib import Path

from debt_schedule import answer_lines, grade

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/005/caterpillar-maturities.csv"
EXPECTED = answer_lines(SOURCE, 'caterpillar', ['Machinery', 'Financial products', 'Consolidated'])


def check(run):
    return grade(run, EXPECTED)
