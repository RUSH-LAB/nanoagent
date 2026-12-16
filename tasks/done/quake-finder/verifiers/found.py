"""A case's answer lines, computed by the student's rules (quakes.py) from the catalog events the verifier holds, and
the check of a run's answer."""

import json
import re
from collections import namedtuple
from pathlib import Path

from quakes import CITIES, closest, distance_km, largest, qualifying

Event = namedtuple("Event", "id time_ms magnitude distance_km")


def answer(city, year, min_magnitude, radius_km, events):
    """`Count: N`, `Quakes: ids oldest first`, `Largest: id`, `Closest: id`; the id lines are `none` when N is 0.
    ``events``: (id, time_ms, magnitude text, latitude, longitude) as the catalog gave them."""
    lat, lon, _ = CITIES[city]
    found = qualifying(city, year, min_magnitude, radius_km,
                       [Event(i, t, m, distance_km(lat, lon, la, lo)) for i, t, m, la, lo in events])
    if not found:
        return ["Count: 0", "Quakes: none", "Largest: none", "Closest: none"]
    return [f"Count: {len(found)}", f"Quakes: {', '.join(e.id for e in found)}", f"Largest: {largest(found).id}",
            f"Closest: {closest(found).id}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s*,\s*", ", ", re.sub(r"\s*:\s*", ": ", line, count=1)) for line in got]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the quakes, the largest and the closest are right"}
