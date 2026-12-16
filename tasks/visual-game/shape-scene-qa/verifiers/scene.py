"""The shared solver and check of shape-scene-qa: the picture's objects found by the submission's detect, and the
question (from the message) answered by its questions.answer."""

import json
import re
from pathlib import Path

from PIL import Image

from detect import detect
from questions import answer

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def question(ask, target, relation, anchor=None):
    """A question in the submission's form; a filter is (size, color, shape), each "any" when the message does not
    name it."""
    keys = ("size", "color", "shape")
    return {"ask": ask, "target": dict(zip(keys, target)), "relation": relation,
            "anchor": dict(zip(keys, anchor or ("any", "any", "any")))}


def expected(case: str, name: str, asked: dict) -> list[str]:
    with Image.open(FILES / case / name) as image:
        objects = [{"id": o.id, "shape": o.shape.value, "color": o.color.value, "size": o.size.value, "x": o.x,
                    "y": o.y} for o in detect(image)]
    return [f"Answer: {answer(objects, asked)[2]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": "the question's answer"}
