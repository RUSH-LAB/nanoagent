"""Use case 004 of spreadsheet-recalc: are the requested cells' values right?

The reply must carry one `Label: value` line per EXPECTED key (bullets, bold, backticks and letter case aside; the last such line counts). Numbers compare within 1e-6 times the larger of 1 and the expected value. Text compares case-insensitively.
"""

import json
import re
from pathlib import Path

EXPECTED = {'A1': 4.0, 'A2': 64.0, 'A3': 3.0, 'A4': 'TRUE', 'A5': 'TRUE', 'A6': 'FALSE', 'A7': 4.0, 'A8': '#NUM!'}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    found = {}
    for line in replies[-1].splitlines():
        line = re.sub(r"[*_`]", "", line).strip().lstrip("-•>").strip()
        match = re.match(r"([A-Za-z][A-Za-z0-9 ()/%#'.-]*?)\s*:\s*(.+)$", line)
        if match:
            found[match.group(1).strip().lower()] = match.group(2).strip()
    for label, want in EXPECTED.items():
        got = found.get(label.lower())
        if got is None:
            return {"correct": False, "reason": f"the reply has no '{label}:' line"}
        if isinstance(want, list):
            items = [] if got.lower().rstrip(".") == "none" else [item.strip().rstrip(".").lower() for item in got.split(",")]
            correct = items == [str(item).lower() for item in want]
        elif isinstance(want, str):
            correct = got.lower().rstrip(".") == want.lower()
        else:
            text = re.sub(r"(?i)^(?:[A-Z]{3}\s*)?[$£€]?\s*|\s*(?:%|[A-Z]{3})?\.?$", "", got.replace(",", ""))
            try:
                correct = abs(float(text) - want) <= 1e-6 * max(1, abs(want))
            except ValueError:
                correct = False
        if not correct:
            return {"correct": False, "reason": f"the reply says '{label}: {got}', not {want}"}
    return {"correct": True, "reason": "every line matches"}
