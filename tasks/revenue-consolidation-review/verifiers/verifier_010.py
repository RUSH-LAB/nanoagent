from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/010/alphabet-filing.csv")
EXPECTED = [display(100*(cell(1, 3)-cell(1, 1))/(cell(3, 3)-cell(3, 1)))]


def check(run):
    return grade(run, EXPECTED)
