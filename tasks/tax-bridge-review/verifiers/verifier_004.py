from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/004/microsoft-filing.csv")
EXPECTED = [display(-100*(cell(6, 1)+cell(7, 1)))]


def check(run):
    return grade(run, EXPECTED)
