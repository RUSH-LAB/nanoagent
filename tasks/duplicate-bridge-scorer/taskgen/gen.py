"""Writes duplicate-bridge-scorer's starting files: each session's travellers as the club's results spreadsheet export,
from the submission's fictional sessions (src/plugin/data/sessions.json), the result written as =, +n or -n.

    python3 gen.py <repo root>
"""

import csv
import io
import json
import re
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
SESSIONS = json.loads((REPO / "submissions/duplicate-bridge-scorer/src/plugin/data/sessions.json").read_text())["sessions"]
ROOT = REPO / "tasks/duplicate-bridge-scorer/use-cases/files"


def result(contract, tricks):
    if contract == "PASS":
        return ""
    needed = int(re.match(r"\d", contract).group()) + 6
    return "=" if tricks == needed else f"{tricks - needed:+d}"


def export(session):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(["Board", "Table", "NS Pair", "EW Pair", "Contract", "By", "Result"])
    for board in session["boards"]:
        for r in board["results"]:
            writer.writerow([board["board"], r["table"], r["ns_pair"], r["ew_pair"], r["contract"], r["declarer"],
                             result(r["contract"], r["tricks"])])
    return out.getvalue()


WHERE = {"001": "riverside-2026-10-06", "002": "riverside-2026-10-13", "004": "riverside-2026-10-06",
         "005": "riverside-2026-10-06"}
for case, session_id in WHERE.items():
    session = next(s for s in SESSIONS if s["id"] == session_id)
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / f"{session_id}.csv").write_text(export(session), encoding="utf-8")
