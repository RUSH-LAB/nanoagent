from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/008/meta-filing.csv")
EXPECTED = [display(100*cell(10, 2)/(cell(9, 2)+cell(10, 2)))]


def check(run):
    return grade(run, EXPECTED)
