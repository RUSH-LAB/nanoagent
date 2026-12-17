from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/003/gs-filing.csv")
EXPECTED = [display(cell(10, 1)-cell(22, 1))]


def check(run):
    return grade(run, EXPECTED)
