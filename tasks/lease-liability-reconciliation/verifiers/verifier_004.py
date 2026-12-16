from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/004/apple-filing.csv")
EXPECTED = [display(100*cell(5, 3)/cell(6, 3))]


def check(run):
    return grade(run, EXPECTED)
