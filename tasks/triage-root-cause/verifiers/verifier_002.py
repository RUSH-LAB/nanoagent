"""Use case 002 of triage-root-cause: does the final reply name the right root cause?

The reply must carry one `Label: value` line per EXPECTED key (bullets, bold, backticks and letter case aside; the last such line counts). Numbers compare to the cent; text compares case-insensitively, spacing around commas aside.
"""

import json
import re
from pathlib import Path

EXPECTED = {'Root cause': 'gateway-svc', 'Blast radius': 7, 'Other candidates': 'feed-svc, ratings-db'}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    found = {}
    for line in replies[-1].splitlines():
        line = re.sub(r"[*_`]", "", line).strip().lstrip("-•>").strip()
        match = re.match(r"([A-Za-z][A-Za-z0-9 ()/%'#-]*?)\s*:\s*(.+)$", line)
        if match:
            found[match.group(1).strip().lower()] = match.group(2).strip()
    for label, want in EXPECTED.items():
        got = found.get(label.lower())
        if got is None:
            return {"correct": False, "reason": f"the reply has no '{label}:' line"}
        if isinstance(want, str):
            correct = re.sub(r"\s*,\s*", ", ", " ".join(got.lower().rstrip(".").split())) == want.lower()
        else:
            text = re.sub(r"(?i)^(?:[A-Z]{3}\s*)?[$£€]?\s*|\s*(?:[A-Z]{3})?\.?$", "", got.replace(",", ""))
            try:
                correct = abs(float(text) - want) < 0.005
            except ValueError:
                correct = False
        if not correct:
            return {"correct": False, "reason": f"the reply says '{label}: {got}', not {want}"}
    return {"correct": True, "reason": "every line matches"}
