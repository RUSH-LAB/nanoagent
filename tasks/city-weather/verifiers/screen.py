"""The student's screen_cities rule (weather.py) over a case's saved values, and the check of a run's answer."""

import json
import re
from pathlib import Path


def screened(values, comparison, threshold):
    """`city: value` lines for every city at or above (at_least) or at or below (at_most) the threshold, highest
    first for at_least and lowest first for at_most, ties by city; ["none"] when no city qualifies."""
    at_least = comparison == "at_least"
    cities = [(city, value) for city, value in values.items()
              if (value >= threshold if at_least else value <= threshold)]
    cities.sort(key=lambda item: (-item[1] if at_least else item[1], item[0]))
    return [f"{city}: {value}" for city, value in cities] or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for line, want in zip(got, expected):
        city, _, value = want.rpartition(": ")
        name, _, number = line.rpartition(":")
        try:
            right = line.lower() == want.lower() if not city else (
                name.strip().lower() == city.lower() and float(number.replace("°C", "").replace("mm", "")) == float(value))
        except ValueError:
            right = False
        if not right:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every city and value is right"}
