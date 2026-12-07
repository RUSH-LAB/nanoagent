"""A case's SRT file read into the student's cues, the student's checks.expected applied, and the result written in
the skill's form: fixed.srt and the reply's Dropped line."""

import json
import re
from pathlib import Path

from checks import expected as repair

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
TIME = r"(\d\d):(\d\d):(\d\d),(\d\d\d)"


def milliseconds(hours, minutes, seconds, millis):
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def stamp(ms):
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def parse(text):
    """[{"id", "start_ms", "end_ms", "text"}] of an SRT text, the id being the cue's number in the file."""
    text = text.lstrip("﻿").replace("\r\n", "\n")
    cues = []
    for block in re.split(r"\n[ \t]*\n", text.strip()):
        lines = [line.rstrip() for line in block.strip().split("\n")]
        match = re.fullmatch(rf"\s*{TIME} --> {TIME}\s*", lines[1]) if len(lines) >= 3 else None
        if not match or not lines[0].strip().isdigit():
            raise ValueError(f"not an SRT cue: {block!r}")
        values = match.groups()
        cues.append({"id": lines[0].strip(), "start_ms": milliseconds(*values[:4]), "end_ms": milliseconds(*values[4:]),
                     "text": "\n".join(lines[2:])})
    return cues


def write(cues):
    return "".join(f"{number}\n{stamp(cue['start_ms'])} --> {stamp(cue['end_ms'])}\n{cue['text']}\n\n"
                   for number, cue in enumerate(cues, 1))


def expected(case, name, offset_ms, duration_ms, gap_ms):
    """{"answer": the Dropped line, "files": {"fixed.srt": its text}} for the case's SRT file and the request."""
    task = {"case_id": "", "offset_ms": offset_ms, "duration_ms": duration_ms, "gap_ms": gap_ms}
    _, kept, dropped = repair(task, parse((CASES / case / name).read_text(encoding="utf-8")))
    return {"answer": [f"Dropped: {', '.join(dropped) if dropped else 'none'}"], "files": {"fixed.srt": write(kept)}}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_result(run, expected_result):
    path = Path(run) / "workspace" / "fixed.srt"
    if not path.is_file():
        return {"correct": False, "reason": "fixed.srt was not written"}
    text = path.read_text(encoding="utf-8")
    want = parse(expected_result["files"]["fixed.srt"]) if expected_result["files"]["fixed.srt"] else []
    try:
        got = parse(text) if text.strip() else []
    except ValueError as error:
        return {"correct": False, "reason": f"fixed.srt: {error}"}
    if [cue["id"] for cue in got] != [str(number) for number in range(1, len(got) + 1)]:
        return {"correct": False, "reason": f"fixed.srt is not numbered 1, 2, 3, ...: {[cue['id'] for cue in got]}"}
    for index, cue in enumerate(want):
        if index >= len(got):
            return {"correct": False, "reason": f"fixed.srt stops before cue {index + 1}"}
        if got[index] != cue:
            return {"correct": False, "reason": f"cue {index + 1} of fixed.srt is {got[index]}, expected {cue}"}
    if len(got) > len(want):
        return {"correct": False, "reason": f"fixed.srt has an extra cue {got[len(want)]}"}
    lines = answer_lines(run)
    if lines != expected_result["answer"]:
        return {"correct": False, "reason": f"the answer is {lines}, expected {expected_result['answer']}"}
    return {"correct": True, "reason": "fixed.srt and the dropped cues are right"}
