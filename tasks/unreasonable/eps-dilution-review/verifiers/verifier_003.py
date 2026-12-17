from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/003/meta-filing.csv")
EXPECTED = [display(100*cell(1, 1)/(cell(0, 1)+cell(1, 1)))]


def check(run):
    return grade(run, EXPECTED)
