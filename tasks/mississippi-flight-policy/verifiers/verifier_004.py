"""Use case 004 of mississippi-flight-policy: the booking decision and the offer it names.

The last reply must end with `Decision: book|hold|refuse` and `Offer: <offer id>|none` lines (bullets, bold, backticks and letter case ignored; the last such line counts). Where the rules accept more than one offer, any of them is right.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "decision": "book",
    "offers": [
        "CHQG-UUC5",
        "VBCK-DUKM"
    ]
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    found = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"(?:[-+•]\s*)?(decision|offer)\s*:\s*(.*?)\.?", re.sub(r"[*`]", "", line).strip(), re.IGNORECASE)
        if match:
            found[match[1].lower()] = match[2].strip()
    decision, offer = found.get("decision"), found.get("offer")
    if decision is None or offer is None:
        return {"correct": False, "reason": "the reply lacks a 'Decision:' or an 'Offer:' line"}
    if decision.lower() != EXPECTED["decision"]:
        return {"correct": False, "reason": f"the decision is '{decision}', not '{EXPECTED['decision']}'"}
    accepted = [item.upper() for item in EXPECTED["offers"]] or ["NONE"]
    if offer.upper() not in accepted:
        return {"correct": False, "reason": f"the offer is '{offer}', not one of {accepted}"}
    return {"correct": True, "reason": f"{decision} {offer} is right"}
