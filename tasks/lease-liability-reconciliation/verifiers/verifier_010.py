from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/010/apple-filing.csv")
EXPECTED = [display(cell(1, 1)+cell(1, 2)+cell(2, 1)+cell(2, 2))]


def check(run):
    return grade(run, EXPECTED)
