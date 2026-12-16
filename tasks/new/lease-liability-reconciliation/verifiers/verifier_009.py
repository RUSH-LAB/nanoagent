from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/009/gs-filing.csv")
EXPECTED = [display(cell(2, 1)-cell(15, 1))]


def check(run):
    return grade(run, EXPECTED)
