from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/005/caterpillar-filing.csv")
EXPECTED = [display(100*cell(0, 6)/cell(0, 7))]


def check(run):
    return grade(run, EXPECTED)
