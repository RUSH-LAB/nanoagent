"""A case's answer, every current source its filter matches (the student's sources.matching), and the check of a
run's answer."""

import json
import re
from pathlib import Path

from contract import AccessMethod, Domain, Format, License, SourceFilter
from sources import catalog, matching

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def answer(export, domains=(), formats=(), access_methods=(), licenses=(), updated_since=0):
    """The skill's answer lines for case file ``export`` (e.g. "001/catalog_export.json") and the filter the prompt
    states in words; an empty list keeps every value, 0 every year."""
    wanted = SourceFilter(
        [Domain(value) for value in domains],
        [Format(value) for value in formats],
        [AccessMethod(value) for value in access_methods],
        [License(value) for value in licenses],
        updated_since,
    )
    found = matching(catalog(FILES / export), wanted)
    return [f"{source.id} {source.access_method.value}" for source in found] + [f"Total: {len(found)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    lines = [re.sub(r"\s+", " ", line) for line in lines]
    for line, want in zip(lines, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every matching current source is listed, in catalog order"}
