"""A case's answer from its saved download parts, using the student's checks.expected, and the check of a run.

Each part is a file `bytes_<start>-<end>.part` in the case's parts folder: the bytes one range request returned,
which belong at offset <start>; a part may hold fewer bytes than its name asks for, even none.
"""

import json
import re
from pathlib import Path

from checks import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
PART = re.compile(r"bytes_(\d+)-(\d+)\.part")


def ranges(items):
    return ", ".join(f"{item['start']}-{item['end'] - 1}" for item in items) or "none"


def answer(case, folder, size, name):
    """EXPECTED for case ``case``: its parts in ``folder``, the file's ``size`` in bytes the prompt gives, and the
    ``name`` the reassembled file is saved as, which only a complete file gets."""
    fragments = []
    for path in sorted((FILES / case / folder).iterdir()):
        start = int(PART.fullmatch(path.name).group(1))
        fragments.append({"id": path.name, "offset": start, "data_hex": path.read_bytes().hex()})
    found = expected({"size": size, "fragments": fragments})
    lines = [
        f"Status: {found['status']}",
        f"Missing: {ranges(found['missing'])}",
        f"Conflicting: {ranges(found['conflicts'])}",
    ]
    if found["status"] != "complete":
        return lines
    return {"answer": lines, "files": {name: bytes(found["cells"]).decode("utf-8")}}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_result, name):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    want = expected_result["answer"] if isinstance(expected_result, dict) else expected_result
    if len(lines) != len(want):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(want)}"}
    for line, right in zip(lines, want):
        if re.sub(r"\s*,\s*", ", ", re.sub(r"\s+", " ", line)) != right:
            return {"correct": False, "reason": f"got {line!r}, expected {right!r}"}
    saved = Path(run) / "workspace" / name
    if not isinstance(expected_result, dict):
        if saved.exists():
            return {"correct": False, "reason": f"{name} was saved, though the file cannot be completed"}
        return {"correct": True, "reason": "the report is right and no file was saved"}
    if not saved.is_file():
        return {"correct": False, "reason": f"{name} was not saved"}
    if saved.read_bytes() != expected_result["files"][name].encode("utf-8"):
        return {"correct": False, "reason": f"{name} does not hold the reassembled bytes"}
    return {"correct": True, "reason": "the report is right and the file is reassembled exactly"}
