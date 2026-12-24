from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/001/apple-filing.csv")
EXPECTED = [display(cell(6, 2)+cell(7, 2))]


def check(run):
    return grade(run, EXPECTED)
