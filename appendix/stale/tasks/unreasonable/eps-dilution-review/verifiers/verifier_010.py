from pathlib import Path

from filing import display, grade, read_cells

cell = read_cells(Path(__file__).resolve().parents[1] / "use-cases/files/010/apple-filing.csv")
EXPECTED = [display((cell(3, 3)+cell(4, 3)-cell(3, 1)-cell(4, 1))/1000)]


def check(run):
    return grade(run, EXPECTED)
