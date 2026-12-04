"""Use case 001 of mortgage-payoff: the plan's and the baseline's payoff months and interest, and the savings.

The last reply must hold each EXPECTED label as a `Label: value` line (bullets, bold, backticks, `$` and letter case ignored; the last such line counts).
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "Plan months": "163",
    "Plan interest": "83934.61",
    "Baseline months": "207",
    "Baseline interest": "109805.22",
    "Months saved": "44",
    "Interest saved": "25870.61"
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    for label, want in EXPECTED.items():
        found = None
        for line in replies[-1].splitlines():
            line = re.sub(r"[*`$]", "", line).replace("\u2212", "-").strip()
            match = re.fullmatch(r"(?:[-+•]\s*|\d+[.)]\s*)?" + re.escape(label) + r"\s*:\s*(.*?)\.?", line, re.IGNORECASE)
            if match:
                found = re.sub(r"\s*,\s*", ", ", re.sub(r"(?<=\d),(?=\d{3}\b)", "", re.sub(r"\s+", " ", match[1]))).lower()
        if found is None:
            return {"correct": False, "reason": f"the reply has no '{label}:' line"}
        if found != want.lower():
            return {"correct": False, "reason": f"{label} is '{found}', not '{want}'"}
    return {"correct": True, "reason": "every line matches"}
