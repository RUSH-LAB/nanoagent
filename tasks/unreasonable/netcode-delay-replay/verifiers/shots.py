"""What every netcode-delay-replay verifier shares: the case's server log (shots.csv, target_history.csv) read into the
student's inputs, each shot judged by the student's rewind.rewind_shot, the answer's two lines as SKILL.md states
(the hits in log order, then the one with the earliest rewound time), and the check of the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from contract import RewindInput, Sample, ShotStatus
from rewind import rewind_shot

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def rows(case, name):
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def judged(case, delay_ms, max_rewind_ms, radius):
    """The answer's lines for the case's log under the server's settings."""
    history = [Sample(tick_ms=int(r["tick_ms"]), x=int(r["x"]), y=int(r["y"])) for r in rows(case, "target_history.csv")]
    hits = []
    for shot in rows(case, "shots.csv"):
        result = rewind_shot(RewindInput(history=history, received_ms=int(shot["received_ms"]),
                                         latency_ms=int(shot["latency_ms"]), delay_ms=delay_ms,
                                         max_rewind_ms=max_rewind_ms, aim_x=int(shot["aim_x"]), aim_y=int(shot["aim_y"]),
                                         radius=radius), None)
        if result.status is ShotStatus.HIT:
            hits.append((result.rewind_ms, shot["shot_id"]))
    first = min(hits, key=lambda hit: hit[0])[1] if hits else "none"
    return [f"Hits: {', '.join(shot_id for _, shot_id in hits) or 'none'}", f"First hit: {first}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_shots(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected}"}
    return {"correct": True, "reason": "the hits and the first hit are right"}
