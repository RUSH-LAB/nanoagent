"""Use case 001 of pt-constraint-check: does the reply end with the right verdict and violations?

The last "Compliant: yes|no" line (bullets, bold and letter case optional) must match EXPECTED, and the
"Violation: <rule> <subject>" lines must name exactly EXPECTED's violations, in any order.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "compliant": False,
    "violations": [
        [
            "disallowed-ticker",
            "CRPT"
        ],
        [
            "max-position",
            "CRPT"
        ],
        [
            "max-sector",
            "Tech"
        ],
        [
            "min-cash",
            "CASH"
        ]
    ]
}

def check(run):
    rules = "max-position|max-sector|min-cash|disallowed-ticker|negative-weight|weights-sum"
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    compliant, found = None, set()
    for line in replies[-1].splitlines():
        line = line.replace("*", "").replace("`", "").strip(" \t-•|")
        verdict = re.fullmatch(r"(?i)compliant\s*:\s*(yes|no)\.?", line)
        if verdict:
            compliant = verdict.group(1).lower() == "yes"
        violation = re.fullmatch(rf"(?i)violation\s*:\s*({rules})\s+(\S+?)\.?", line)
        if violation:
            found.add((violation.group(1).lower(), violation.group(2).upper()))
    if compliant is None:
        return {"correct": False, "reason": "the reply has no \"Compliant: yes|no\" line"}
    if compliant != EXPECTED["compliant"]:
        return {"correct": False, "reason": f"the reply says compliant {compliant}, not {EXPECTED['compliant']}"}
    wanted = {(rule, subject.upper()) for rule, subject in EXPECTED["violations"]}
    if found != wanted:
        return {"correct": False, "reason": f"missing {sorted(wanted - found)}, extra {sorted(found - wanted)}"}
    return {"correct": True, "reason": "the verdict and every violation are right"}
