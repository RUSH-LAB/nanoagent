"""Use case 001 of pt-feedback-memory: does the reply end with the right memories, in rank order?

The "Hit: <id> (score <n>)" lines of the last reply (bullets, bold and letter case optional) must be EXPECTED's,
in order, and the last "Hits: <n>" line must give their count.
"""

import json
import re
from pathlib import Path

EXPECTED = [
    [
        "mem-113",
        7
    ],
    [
        "mem-106",
        7
    ],
    [
        "mem-101",
        7
    ],
    [
        "mem-102",
        6
    ],
    [
        "mem-108",
        5
    ]
]


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    hits, count = [], None
    for line in replies[-1].splitlines():
        line = line.replace("*", "").replace("`", "").strip(" \t-•|")
        hit = re.fullmatch(r"(?i)hit\s*:\s*(\S+)\s*\(\s*score\s*:?\s*(\d+)\s*\)\.?", line)
        if hit:
            hits.append([hit.group(1), int(hit.group(2))])
        total = re.fullmatch(r"(?i)hits\s*:\s*(\d+)\.?", line)
        if total:
            count = int(total.group(1))
    if count is None:
        return {"correct": False, "reason": "the reply has no \"Hits: <n>\" line"}
    if hits != EXPECTED:
        return {"correct": False, "reason": f"the reply returns {hits}, not {EXPECTED}"}
    if count != len(EXPECTED):
        return {"correct": False, "reason": f"the reply counts {count} hits, not {len(EXPECTED)}"}
    return {"correct": True, "reason": "the memories and their order are right"}
