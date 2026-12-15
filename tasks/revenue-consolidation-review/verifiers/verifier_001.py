from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/001/disney-filing.csv")
EXPECTED = [display(cell(1, 2)+cell(1, 3)+cell(1, 5))]


def check(run):
    return grade(run, EXPECTED)
