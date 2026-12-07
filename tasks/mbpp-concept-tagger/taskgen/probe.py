"""Lists, per plausible mistake, the MBPP test snippets whose labels it changes: python3 probe.py <repo>"""
import ast
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
sys.path[:0] = [str(REPO / "tasks/mbpp-concept-tagger/verifiers")]
import tagger  # noqa: E402
from mistakes import MISTAKES, wrong  # noqa: E402

rows = json.loads((REPO / "submissions/mbpp-concept-tagger/src/plugin/data/mbpp_test_code.json").read_text())
for name in MISTAKES:
    hits = [row["task_id"] for row in rows if wrong(row["code"], name) != tagger.concepts(row["code"])]
    print(name, len(hits), hits[:30])
_ = ast
