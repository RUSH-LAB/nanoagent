from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/005/caterpillar-filing.csv")
EXPECTED = [display(-cell(4, 1)-cell(5, 1))]


def check(run):
    return grade(run, EXPECTED)
