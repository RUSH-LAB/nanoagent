"""The shared solver, written from the skill's rules, and the shared check."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
SPEECH = re.compile(r"^(\d\.\d+[a-z]?)\s+([A-Z][A-Z .']*?):\s+(.+)$")
ID = r"(\d\.\d+[a-z]?)"


def words(text):
    return re.findall(r"[a-z0-9]+", text.casefold().replace("'", "").replace("’", ""))


def read_script(folder):
    """The speeches in order, each {"id", "scene", "who", "text", "cut"}."""
    speeches, scene = [], None
    for line in (folder / "script.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith(("ACT ", "SCENE ")):
            scene = line if line.startswith("SCENE ") else scene
        elif found := SPEECH.match(line):
            number, who, text = found.groups()
            speeches.append({"id": number, "scene": (number[0], scene), "who": who, "text": text, "cut": False})
    return speeches


def changes(folder):
    """Every line under SCRIPT CHANGES, report by report."""
    for path in sorted(folder.glob("Rehearsal report *.txt")):
        inside = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.isupper() and line.strip():
                inside = line.strip() == "SCRIPT CHANGES"
            elif inside and line.strip() not in ("", "None today."):
                yield line.strip()


def apply(speeches, change):
    def at(number):
        return next(n for n, speech in enumerate(speeches) if speech["id"] == number)

    if change.startswith("Tried: "):
        return
    if m := re.fullmatch(rf"(?:Cut|Keep the cut of) {ID}\.", change):
        speeches[at(m[1])]["cut"] = True
    elif m := re.fullmatch(rf"Cut {ID} to {ID}\.", change):
        for speech in speeches[at(m[1]) : at(m[2]) + 1]:
            speech["cut"] = True
    elif m := re.fullmatch(rf"Restore {ID}\.", change):
        speeches[at(m[1])]["cut"] = False
    elif m := re.fullmatch(rf"{ID} now goes to ([A-Z][A-Z .']*)\.", change):
        speeches[at(m[1])]["who"] = m[2]
    elif m := re.fullmatch(rf"Change {ID} to: (.+)", change):
        speeches[at(m[1])]["text"] = m[2]
    elif m := re.fullmatch(rf"New speech {ID} after {ID}, ([A-Z][A-Z .']*): (.+)", change):
        place = at(m[2])
        speeches.insert(place + 1, {"id": m[1], "scene": speeches[place]["scene"], "who": m[3], "text": m[4], "cut": False})
    elif m := re.fullmatch(rf"Move {ID} to after {ID}\.", change):
        moved = speeches.pop(at(m[1]))
        place = at(m[2])
        moved["scene"] = speeches[place]["scene"]
        speeches.insert(place + 1, moved)
    else:
        raise ValueError(f"a change in no known form: {change!r}")


def part(folder, character):
    speeches = read_script(folder)
    for change in changes(folder):
        apply(speeches, change)
    lines, live = [], [speech for speech in speeches if not speech["cut"]]
    for n, speech in enumerate(live):
        if speech["who"] != character:
            continue
        cue = next((s for s in reversed(live[:n]) if s["scene"] == speech["scene"] and s["who"] != character), None)
        tail = " ".join(cue["text"].split()[-3:]) if cue else "none"
        lines.append(f"{speech['id']} | {cue['who'] if cue else 'none'} | {tail} | {speech['text']}")
    return lines


def expected(case, character):
    return part(FILES / case, character)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, wanted):
    given = answer_lines(run)
    if given is None:
        return {"correct": False, "reason": "the reply has no <answer> block"}
    for want, got in zip(wanted, given):
        a, b = [p.strip() for p in want.split("|", 3)], [p.strip() for p in got.split("|", 3)]
        if len(b) != 4:
            return {"correct": False, "reason": f"line does not have four parts: {got!r}"}
        for label, x, y in zip(("number", "cue speaker", "cue words", "your words"), a, b):
            if (x != y) if label == "number" else (words(x) != words(y)):
                return {"correct": False, "reason": f"speech {a[0]}: {label} should be {x!r}, got {y!r}"}
    if len(wanted) != len(given):
        return {"correct": False, "reason": f"expected {len(wanted)} speeches, got {len(given)}"}
    return {"correct": True, "reason": f"all {len(wanted)} speeches are right"}
