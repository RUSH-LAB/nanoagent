"""Writes mnist-math's verifier_NNN.py from the SHEETS blocks gen_sheets.py printed into sheets.txt.

usage: python write_verifiers.py <repo tasks/mnist-math>"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPERATIONS = {"001": "add", "002": "subtract", "003": "average", "004": "divide", "005": "add"}
TEMPLATE = '''"""Use case {case} of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {{
{body}}}
EXPECTED = solve("{operation}", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
'''

blocks = re.split(r"^# (\d{3})\n", (HERE / "sheets.txt").read_text(), flags=re.M)[1:]
for case, body in zip(blocks[::2], blocks[1::2]):
    path = Path(sys.argv[1]) / "verifiers" / f"verifier_{case}.py"
    path.write_text(TEMPLATE.format(case=case, body=body, operation=OPERATIONS[case]))
