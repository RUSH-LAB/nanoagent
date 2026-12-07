"""The reply check every cipher-crack verifier shares: the last answer block holds exactly the Key and Message lines."""

import json
import re
from pathlib import Path


def check_reply(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"the answer has {line!r} where {right!r} belongs"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "the key and the message are right"}
