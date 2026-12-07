"""What every gapmap-rater-agreement verifier shares: the case's ratings.csv (one row per gap, one column per rater,
blank where the rater did not rate it) read into the student's table, the student's agreement (rules.agreement) for
the raters and labels the prompt names, and the reply's lines checked."""

import csv
import json
import re
from pathlib import Path

from rules import agreement

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def gaps(case):
    with (FILES / case / "ratings.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [{"gap_id": row["gap_id"], "ratings": {rater: label for rater, label in row.items()
                                                  if rater.startswith("R") and label}} for row in rows]


def answer(case, labels, raters):
    result = agreement(labels, gaps(case), raters)
    kappa = result["kappa"]
    lines = [f"Complete gaps: {result['complete_gaps']}",
             "Votes: " + ", ".join(f"{total['label']} {total['votes']}" for total in result["label_totals"]),
             "Kappa: " + ("none" if kappa is None else f"{kappa['numerator']}/{kappa['denominator']}")]
    for gap in result["gaps"]:
        lines.append(f"{gap['gap_id']}: {gap['majority'] or 'none'}" + (", unanimous" if gap["unanimous"] else ""))
    return lines


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": f"the answer's {len(expected)} lines are right"}
