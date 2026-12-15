from pathlib import Path

from debt_schedule import answer_lines, grade

SOURCE = Path(__file__).resolve().parents[1] / "use-cases/files/002/ford-maturities.csv"
EXPECTED = answer_lines(SOURCE, 'ford', ['FY2025', 'FY2026', 'Total'])


def check(run):
    return grade(run, EXPECTED)
