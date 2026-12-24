from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/008/ford-filing.csv")
EXPECTED = [display(100*(cell(0, 3)/cell(1, 3)-cell(0, 3)/cell(3, 3)))]


def check(run):
    return grade(run, EXPECTED)
