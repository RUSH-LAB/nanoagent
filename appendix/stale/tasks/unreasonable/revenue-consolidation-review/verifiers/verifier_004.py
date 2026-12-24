from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/004/alphabet-filing.csv")
EXPECTED = [display(cell(9, 3)-cell(5, 3)-cell(6, 3)-cell(7, 3))]


def check(run):
    return grade(run, EXPECTED)
