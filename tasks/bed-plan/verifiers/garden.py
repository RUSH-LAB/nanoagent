"""The shared solver, written from the skill's rules, and the shared check."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
THIS_YEAR = 2027


def seeds(folder):
    """(crop or variety -> crop, crop -> family)."""
    crop_of, family, current = {}, {}, None
    for line in (folder / "Seed list.txt").read_text(encoding="utf-8").splitlines():
        if found := re.fullmatch(r"(.+?) \((.+?) family\)(?:: (.+))?", line.strip()):
            current, family[found[1]] = found[1], found[2]
            for name in [found[1], *(found[3] or "").split(", ")]:
                if name:
                    crop_of[name.lower()] = current
    return crop_of, family


def judge(folder, wanted):
    crop_of, family = seeds(folder)
    beds = int(re.search(r"(\d+) beds", (folder / "Seed list.txt").read_text(encoding="utf-8"))[1])
    grown, standing, clubroot = [], {n: set() for n in range(1, beds + 1)}, set()
    for path in sorted(folder.glob("Garden diary *.txt")):
        year = int(path.stem.split()[-1])
        for line in path.read_text(encoding="utf-8").splitlines():
            found = re.search(r"Bed (\d+): (planted|sowed|cleared the|found clubroot) ?([A-Za-z' ]*)", line)
            if not found:
                continue
            bed, action = int(found[1]), found[2]
            if action == "found clubroot":
                if year >= THIS_YEAR - 7:
                    clubroot.add(bed)
                continue
            crop = crop_of[found[3].strip().lower()]
            if action == "cleared the":
                standing[bed].discard(crop)
            else:
                standing[bed].add(crop)
                grown.append((year, bed, crop))
    lines = []
    for crop in sorted(wanted):
        kind = family[crop]
        gap = 1 if kind == "daisy" else 3
        rival = {"onion": "pea and bean", "pea and bean": "onion"}.get(kind)
        fits = [
            str(bed)
            for bed in range(1, beds + 1)
            if not standing[bed]
            and not any(b == bed and year >= THIS_YEAR - gap and family[c] == kind for year, b, c in grown)
            and not (kind == "cabbage" and bed in clubroot)
            and not any(family[c] == rival for n in (bed - 1, bed + 1) for c in standing.get(n, ()))
        ]
        lines.append(f"{crop} | {', '.join(fits) or 'none'}")
    return lines


def expected(case, wanted):
    return judge(FILES / case, wanted)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, wanted):
    given = answer_lines(run)
    if given is None:
        return {"correct": False, "reason": "the reply has no <answer> block"}

    def plain(line):
        return [part.replace(" ", "").lower() for part in line.split("|")]

    for want, got in zip(wanted, given):
        if plain(want) != plain(got):
            return {"correct": False, "reason": f"expected {want!r}, got {got!r}"}
    if len(wanted) != len(given):
        return {"correct": False, "reason": f"expected {len(wanted)} lines, got {len(given)}"}
    return {"correct": True, "reason": f"all {len(wanted)} lines are right"}
