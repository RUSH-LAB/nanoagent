"""The shared solver and check of context-trimmer: a session log read into the submission's Conversation, trimmed by
its rules.trim, and written as the skill's answer lines."""

import json
import re
from pathlib import Path

from contract import Conversation, Message, Role
from rules import trim

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def conversation(case: str, log: str, limit: int) -> Conversation:
    """use-cases/files/<case>/<log>, one JSON message a line, with the window the person states."""
    messages = []
    for line in (FILES / case / log).read_text(encoding="utf-8").splitlines():
        if line.strip():
            item = json.loads(line)
            messages.append(Message(id=item["id"], role=Role(item["role"]), tokens=item["tokens"], answers=item.get("answers")))
    return Conversation(name=Path(log).stem, limit=limit, messages=messages)


def lines(case: str, logs: list[str], limit: int) -> list[str]:
    """Per session, in the order given: its status and total, then its kept and its evicted ids."""
    out = []
    for log in logs:
        made = trim(conversation(case, log, limit))
        out += [f"Session {Path(log).stem}: {made.status.value}, {made.total} tokens",
                f"Kept: {' '.join(made.kept)}",
                f"Evicted: {' '.join(made.evicted) if made.evicted else 'none'}"]
    return out


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, (line, want) in enumerate(zip(got, expected), start=1):
        if line != want:
            return {"correct": False, "reason": f"answer line {index} is {line!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every session trimmed as the policy says"}
