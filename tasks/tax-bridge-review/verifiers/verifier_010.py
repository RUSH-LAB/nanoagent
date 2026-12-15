from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/010/caterpillar-filing.csv")
EXPECTED = [display(cell(0, 4)+cell(2, 4)+cell(3, 4)+cell(4, 4)+cell(5, 4)+cell(6, 4)+cell(7, 4))]


def check(run):
    return grade(run, EXPECTED)
