"""Lays the old per-number MNIST strips of mnist-math onto scanned sheets: one PNG per sheet of squared paper with
28-pixel boxes, white paper and dark ink (each digit box is its MNIST sample inverted), one number per row of boxes.
Writes the sheets into the task and prints each verifier's SHEETS block.

usage: python gen_sheets.py <repo tasks/mnist-math>"""

import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
OLD = HERE / "old"
BOX = 28

# case -> list of (sheet name, slice of the old case's numbers, row indexes of numbers after which a blank row follows)
CASES = {
    "001": [("lemonade.png", slice(0, 50), {6, 13, 20, 27, 34, 41, 48})],
    "002": [("budget.png", slice(0, 36), {0})],
    "003": [("marks_9b.png", slice(0, 40), set()), ("marks_9a.png", slice(40, 80), set())],
    "004": [("note.png", slice(0, 2), set())],
    "005": [("stock_count.png", slice(0, 40), set())],
}


def old_numbers(case):
    """(old file, digits, samples comment) per number of the old case, in its order."""
    text = (OLD / f"verifier_{case}.py").read_text()
    return re.findall(r'^\s*"(\d+)",\s*#\s*(\S+\.png): (.+)$', text, re.M)


def main():
    task = Path(sys.argv[1])
    for case, sheets in CASES.items():
        numbers = old_numbers(case)
        out = task / "use-cases/files" / case
        out.mkdir(parents=True, exist_ok=True)
        print(f"# {case}")
        for name, part, gaps in sheets:
            chosen = numbers[part]
            rows, row = [], 1  # row 0 is the top margin
            for index, number in enumerate(chosen):
                rows.append((row, number))
                row += 2 if index in gaps else 1
            width = max(len(digits) for _, (digits, _, _) in rows) + 3
            sheet = Image.new("L", (width * BOX, (row + 1) * BOX), 255)
            print(f'    "{name}": [')
            for r, (digits, old_file, samples) in rows:
                strip = Image.open(OLD / "files" / case / old_file)
                assert strip.mode == "L" and strip.size == (len(digits) * BOX, BOX), old_file
                sheet.paste(ImageOps.invert(strip), (0, r * BOX))
                print(f'        "{digits}",  # row {r}: {samples}')
            print("    ],")
            sheet.save(out / name, optimize=True)


main()
