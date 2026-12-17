from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/001/apple-filing.csv")
EXPECTED = [display(1000*cell(1, 1)/(cell(3, 1)+cell(4, 1)))]


def check(run):
    return grade(run, EXPECTED)
