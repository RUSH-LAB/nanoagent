from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/002/meta-filing.csv")
EXPECTED = [display(cell(2, 1)-cell(0, 1))]


def check(run):
    return grade(run, EXPECTED)
