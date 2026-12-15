from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/007/disney-filing.csv")
EXPECTED = [display(abs(cell(1, 5))-abs(cell(13, 5)))]


def check(run):
    return grade(run, EXPECTED)
