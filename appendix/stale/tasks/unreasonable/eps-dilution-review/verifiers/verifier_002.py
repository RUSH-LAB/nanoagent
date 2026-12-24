from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/002/ford-filing.csv")
EXPECTED = [display(cell(0, 1)/(cell(1, 1)+cell(2, 1)))]


def check(run):
    return grade(run, EXPECTED)
