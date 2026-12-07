"""Writes sportsbrief-dedup's files: each case's stories.csv, the newsroom CMS's export of a week's syndicated
stories (one of the submission's three corpora), and the verifier's copy of the submission's rules.

    python3 gen.py <repo root>
"""

import csv
import io
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
T = REPO / "tasks/sportsbrief-dedup"
PLUGIN = REPO / "submissions/sportsbrief-dedup/src/plugin"
sys.path.insert(0, str(PLUGIN))
from data import CORPORA  # noqa: E402

CASES = {"001": "week-01", "002": "week-02", "003": "week-03", "004": "week-01", "005": "week-03"}

for case, corpus in CASES.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(["Story ID", "Published (UTC)", "Source", "Text"])
    for report in CORPORA[corpus]:
        writer.writerow([report["id"], report["published"], report["source"], report["text"]])
    (T / f"use-cases/files/{case}").mkdir(parents=True, exist_ok=True)
    (T / f"use-cases/files/{case}/stories.csv").write_text(out.getvalue(), encoding="utf-8")

(T / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copyfile(PLUGIN / "rules.py", T / "verifiers/rules.py")
