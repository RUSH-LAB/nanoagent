from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/001/meta-filing.csv")
EXPECTED = [display(cell(0, 1)-cell(7, 1))]


def check(run):
    return grade(run, EXPECTED)
