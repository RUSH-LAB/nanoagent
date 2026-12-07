"""Cuts the student's src/plugin/editor.py to its edits and shortest: python3 cut.py <repo>"""

import sys
from pathlib import Path

REPO = Path(sys.argv[1])
lines = (REPO / "submissions/photo-editor/src/plugin/editor.py").read_text(encoding="utf-8").splitlines()
end = lines.index("def pictures_problem(given: PicturesInput) -> str | None:")
dropped = ("from slimconfig", "from contract", "import json", "from pathlib", "QUESTION = ", "MOST_TRIES = ", "VIEW_FILE = ")
kept = [line for line in lines[:end] if not line.startswith(dropped)]
head = ['"""The student\'s src/plugin/editor.py, cut to its edits (rotate, flip, recolor) and shortest, the fewest edits',
        'that make the target; the tools around them are left out."""', ""]
out = REPO / "tasks/photo-editor/verifiers/editor.py"
out.parent.mkdir(parents=True, exist_ok=True)
text = "\n".join(head + kept).rstrip() + "\n"
while "\n\n\n\n" in text:
    text = text.replace("\n\n\n\n", "\n\n\n")
out.write_text(text, encoding="utf-8")
