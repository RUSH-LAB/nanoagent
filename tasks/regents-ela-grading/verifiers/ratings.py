"""Official practice-paper levels are hidden annotations. Derive each packet's roster and histogram."""

import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def expected(case):
    levels = json.loads((HERE / "levels.json").read_text())[case]
    papers = sorted(p.name[:-6] for p in (HERE.parent / "use-cases/files" / case).glob("P?-?-1.png"))
    if sorted(levels) != papers:
        raise ValueError("Packet and annotations disagree")
    result = []
    for part, maximum in [("P2", 6), ("P3", 4)]:
        group = [name for name in papers if name.startswith(part)]
        if group:
            scores = [levels[name] for name in group]
            result.extend(f"{name} {levels[name]}" for name in group)
            result.append(f"{part} counts " + " ".join(str(scores.count(i)) for i in range(maximum + 1)))
    return result


def verify(run, wanted):
    entries = json.loads((Path(run) / "transcript.json").read_text())["entries"]
    replies = [e["content"] for e in entries if e["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    lines = [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()] if blocks else []
    for actual, correct in zip(lines, wanted):
        if actual != correct:
            return {"correct": False, "reason": f"expected {correct!r}, got {actual!r}"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"expected {len(wanted)} lines, got {len(lines)}"}
    return {"correct": True, "reason": "All levels and counts agree"}
