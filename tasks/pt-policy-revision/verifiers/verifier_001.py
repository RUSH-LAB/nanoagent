"""Use case 001 of pt-policy-revision: does the final reply give the right threshold, costs and rows?

The reply must carry one `Label: value` line per EXPECTED key (bullets, bold, backticks and letter case aside; the last such line counts). Numbers compare exactly; the row ids compare as an ordered comma-separated list (`none` for an empty one), case aside.
"""

import json
import re
from pathlib import Path

EXPECTED = {'Chosen threshold': 40, 'Cost at 0': 9, 'Cost at 40': 8, 'Cost at 70': 9, 'Cost at 100': 8, 'Cost at 101': 8, 'Rows used': ['a1', 'b2', 'c3', 'd4', 'e5', 'f6', 'g7', 'h8']}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    found = {}
    for line in replies[-1].splitlines():
        line = re.sub(r"[*_`]", "", line).strip().lstrip("-•>").strip()
        match = re.match(r"([A-Za-z][A-Za-z0-9 ()/%'#.-]*?)\s*:\s*(.+)$", line)
        if match:
            found[match.group(1).strip().lower()] = match.group(2).strip()
    for label, want in EXPECTED.items():
        got = found.get(label.lower())
        if got is None:
            return {"correct": False, "reason": f"the reply has no '{label}:' line"}
        if isinstance(want, list):
            items = [] if got.lower().rstrip(".") == "none" else [item.strip().lower() for item in got.rstrip(".").split(",")]
            correct = items == [str(item).lower() for item in want]
        elif isinstance(want, str):
            correct = got.lower().rstrip(".") == want.lower()
        else:
            text = re.sub(r"(?i)^(?:[A-Z]{3}\s*)?[$£€]?\s*|\s*(?:%|[A-Z]{3})?\.?$", "", got.replace(",", ""))
            try:
                correct = abs(float(text) - want) < 0.005
            except ValueError:
                correct = False
        if not correct:
            return {"correct": False, "reason": f"the reply says '{label}: {got}', not {want}"}
    return {"correct": True, "reason": "every line matches"}
