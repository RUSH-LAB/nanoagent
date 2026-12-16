"""Matched packet tool with responses in their original order."""

import json
from pathlib import Path

from rpc import serve


def packet():
    questions = json.loads(Path("papers.json").read_text())
    for question in questions:
        responses = question.pop("responses")
        question["output_order"] = [item["id"] for item in responses]
        question["batches"] = [responses]
    return json.dumps(questions, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    serve(packet, "Read papers.json in one batch per question, preserving full answers, rubrics and original ID order.", {}, [])
