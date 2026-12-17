from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/008/apple-filing.csv")
EXPECTED = [display((cell(5, 1)-cell(4, 1))-(cell(5, 2)-cell(4, 2)))]


def check(run):
    return grade(run, EXPECTED)
