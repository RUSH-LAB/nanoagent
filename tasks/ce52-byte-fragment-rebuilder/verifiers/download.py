"""The five cases' shared solver: reads an interrupted ranged download as the person has it (the downloader's
<name>.download.json and its <name>.parts/ folder of range files) and runs the student's oracle (checks.expected)."""

import json
import re
from pathlib import Path

from checks import expected

CASES = Path(__file__).resolve().parent.parent / "use-cases"
PART = re.compile(r"(\d+)-(\d+)(?:\.retry\d+)?\.part")


def task(folder, name):
    """The student's task: the file's size from the downloader's state, one fragment per part from the start in its name."""
    size = json.loads((folder / f"{name}.download.json").read_text(encoding="utf-8"))["content_length"]
    fragments = []
    for path in sorted((folder / f"{name}.parts").iterdir()):
        start = int(PART.fullmatch(path.name)[1])
        fragments.append({"id": path.name, "offset": start, "data_hex": path.read_bytes().hex()})
    return {"size": size, "fragments": fragments}


def spans(ranges):
    return ", ".join(f"{span['start']}-{span['end'] - 1}" for span in ranges) or "none"


def solve(folder, name):
    """(the answer's lines, the rebuilt file's text or None when it is not complete)."""
    found = expected(task(folder, name))
    lines = [f"Status: {found['status']}", f"Missing: {spans(found['missing'])}", f"Conflicts: {spans(found['conflicts'])}"]
    return lines, bytes(found["cells"]).decode("utf-8") if found["status"] == "complete" else None


def expected_result(case, name):
    """EXPECTED in the skill's form: the answer's lines, and the rebuilt file when the download is complete."""
    lines, text = solve(CASES / "files" / case, name)
    return {"answer": lines, "files": {name: text}} if text is not None else lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def changed_input(run, case):
    """The first starting file (the state file or a part) the run changed or removed, or None."""
    folder = CASES / "files" / case
    for original in sorted(path for path in folder.rglob("*") if path.is_file()):
        left = Path(run) / "workspace" / original.relative_to(folder)
        if not left.is_file() or left.read_bytes() != original.read_bytes():
            return original.relative_to(folder).as_posix()
    return None


def check(run, expected_value, name, case):
    lines = answer_lines(run)
    want = expected_value["answer"] if isinstance(expected_value, dict) else expected_value
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != want:
        return {"correct": False, "reason": f"the answer is {lines!r}, not {want!r}"}
    rebuilt = Path(run) / "workspace" / name
    if isinstance(expected_value, dict):
        if not rebuilt.is_file():
            return {"correct": False, "reason": f"the download is complete but there is no rebuilt {name}"}
        if rebuilt.read_bytes() != expected_value["files"][name].encode("utf-8"):
            text = rebuilt.read_bytes().decode("utf-8", "replace")
            at = next((i for i, (a, b) in enumerate(zip(text, expected_value["files"][name])) if a != b), min(len(text), len(expected_value["files"][name])))
            word = re.search(r"\S*$", text[:at]).group() + re.match(r"\S*", text[at:]).group()
            return {"correct": False, "reason": f"the rebuilt {name} differs from the original at character {at}, at {word!r}"}
    elif rebuilt.exists():
        return {"correct": False, "reason": f"the download is not complete, yet {name} was written"}
    touched = changed_input(run, case)
    if touched:
        return {"correct": False, "reason": f"{touched} was changed or removed; the state file and parts must stay as they are"}
    return {"correct": True, "reason": "the status, the missing and conflicting ranges and the rebuilt file are right"}
