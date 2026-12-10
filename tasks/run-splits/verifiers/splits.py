"""The shared solver and check of run-splits: EXPECTED is computed from the case's own GPX files, read from
use-cases/files/, by the skill's rules. The check allows each time to be off by one second and the distances by 0.01,
so that a right answer computed in a different but faithful way (other float order, other interpolation code) passes."""

import datetime
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
RADIUS = 6371000.0
UNIT = {"km": 1000.0, "mi": 1609.344}


def segments(case: str) -> list[list[tuple[float, float, float]]]:
    """Every track segment of the case's GPX files, in time order, as (seconds since epoch, lat, lon) points."""
    out = []
    for path in sorted((FILES / case).glob("*.gpx")):
        for seg in ET.parse(path).getroot().iter():
            if not seg.tag.endswith("trkseg"):
                continue
            points = []
            for point in seg:
                if not point.tag.endswith("trkpt"):
                    continue
                stamp = next(child.text for child in point if child.tag.endswith("time"))
                moment = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
                points.append((moment, float(point.get("lat")), float(point.get("lon"))))
            if points:
                out.append(points)
    return sorted(out, key=lambda seg: seg[0][0])


def haversine(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[1], a[2], b[1], b[2]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * RADIUS * math.asin(math.sqrt(h))


def measure(case: str, unit: str) -> dict:
    """The run's distance in units, moving time in seconds, the whole splits' times and the partial split."""
    size = UNIT[unit]
    distance = moving = 0.0
    marks = []  # moving time at which the run reaches each whole unit
    for seg in segments(case):
        for a, b in zip(seg, seg[1:]):
            step, span = haversine(a, b), b[0] - a[0]
            while step > 0 and distance + step >= (len(marks) + 1) * size:
                marks.append(moving + span * ((len(marks) + 1) * size - distance) / step)
            distance += step
            moving += span
    splits = [end - start for start, end in zip([0.0] + marks, marks)]
    left = distance / size - len(marks)
    return {"distance": distance / size, "moving": moving, "splits": splits, "last": (left, moving - (marks[-1] if marks else 0.0)) if left >= 0.01 else None}


def clock(seconds: float) -> str:
    whole = int(seconds + 0.5)
    hours, rest = divmod(whole, 3600)
    return f"{hours}:{rest // 60:02d}:{rest % 60:02d}" if hours else f"{rest // 60}:{rest % 60:02d}"


def answer(case: str, unit: str) -> list[str]:
    """The expected answer lines."""
    m = measure(case, unit)
    lines = [f"Distance: {m['distance']:.2f} {unit}", f"Moving time: {clock(m['moving'])}"]
    lines += [f"Split {k}: {clock(t)}" for k, t in enumerate(m["splits"], 1)]
    if m["last"]:
        lines.append(f"Last: {m['last'][0]:.2f} {unit}, {clock(m['last'][1])}")
    fastest = min(range(len(m["splits"])), key=lambda k: m["splits"][k])
    lines.append(f"Fastest: Split {fastest + 1}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def seconds(text: str) -> int | None:
    parts = text.split(":")
    if not 2 <= len(parts) <= 3 or not all(part.isdigit() for part in parts):
        return None
    total = 0
    for part in parts:
        total = total * 60 + int(part)
    return total


def close(got: str, right: str) -> bool:
    """Equal, or the same line with each number off by at most 0.01 (distances) or 1 second (times)."""
    if got == right:
        return True
    got_parts, right_parts = re.split(r"(\d[\d:.]*)", got), re.split(r"(\d[\d:.]*)", right)
    if len(got_parts) != len(right_parts):
        return False
    for index, (g, r) in enumerate(zip(got_parts, right_parts)):
        if index % 2 == 0 or g == r:
            if g != r:
                return False
            continue
        if ":" in r:
            if seconds(g) is None or abs(seconds(g) - seconds(r)) > 1 or clock(seconds(g)) != g:
                return False
        elif "." in r:
            if not re.fullmatch(r"\d+\.\d\d", g) or abs(float(g) - float(r)) > 0.0100001:
                return False
        else:
            return False
    return True


def check_splits(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if not close(line, right):
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "distance, moving time, every split and the fastest all right"}
