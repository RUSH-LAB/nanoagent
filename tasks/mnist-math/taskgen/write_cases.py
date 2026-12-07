"""Writes mnist-math's use-cases/NNN.json.

usage: python write_cases.py <repo tasks/mnist-math>"""

import json
import sys
from pathlib import Path

CASES = {
    "001": (
        "Hi! My son ran a lemonade stand every day of the summer holidays and wrote down what he took each day, in "
        "pence, one line a day on a sheet of squared paper. I've scanned it, it's lemonade.png. How much did he take "
        "altogether?",
        ["lemonade.png"],
    ),
    "002": (
        "I keep our household budget on paper, the year's budget at the top and every bill written underneath as we "
        "pay it. Here's this year's page scanned in (budget.png). How much have we got left?",
        ["budget.png"],
    ),
    "003": (
        "here are the year 9 quiz marks, my 9B and then Jo's 9A (marks_9b.png and marks_9a.png). whats the year group "
        "average for the report?",
        ["marks_9b.png", "marks_9a.png"],
    ),
    "004": (
        'Forwarded from our treasurer: "Final figure for the appeal is on the note, in pence, with the number of '
        'member clubs underneath. It gets split evenly between the clubs." The note is note.png. How much does each '
        "club get, and how much is left over?",
        ["note.png"],
    ),
    "005": ("Scanned our stock-count form, it's stock_count.png. What's the total count?", ["stock_count.png"]),
}

base = Path(sys.argv[1]) / "use-cases"
for case, (prompt, files) in CASES.items():
    data = {
        "prompt": prompt,
        "verifier": f"verifiers/verifier_{case}.py",
        "files": {name: f"use-cases/files/{case}/{name}" for name in files},
    }
    (base / f"{case}.json").write_text(json.dumps(data, indent=2) + "\n")
