"""A case's answer lines, computed by the student's evaluate_arrival from the signal timings and arrivals, and the
check of a run's answer. Clock times are HH:MM:SS on one day."""

import csv
import json
import re
from pathlib import Path

from contract import IntersectionSchedule, VehicleArrival
from rules import evaluate_arrival

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def seconds(clock):
    hours, minutes, secs = (int(part) for part in clock.split(":"))
    return hours * 3600 + minutes * 60 + secs


def clock(total):
    return f"{total // 3600:02d}:{total // 60 % 60:02d}:{total % 60:02d}"


def timing_sheet(case, name):
    """(intersection, green start, green, yellow, red) rows of a signal timing export."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [(r["Intersection"], r["Green start"], int(r["Green (s)"]), int(r["Yellow (s)"]), int(r["Red (s)"]))
                for r in csv.DictReader(file)]


def arrival_log(case, name):
    """(vehicle, intersection, arrived) rows of an arrival log, in the log's order."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [(r["Vehicle"], r["Intersection"], r["Arrived"]) for r in csv.DictReader(file)]


def answer(signals, arrivals):
    """One `vehicle: color, cross at HH:MM:SS, wait N s` line per arrival, in the given order."""
    schedules = {name: IntersectionSchedule(name, seconds(start), green, yellow, red)
                 for name, start, green, yellow, red in signals}
    lines = []
    for vehicle, intersection, arrived in arrivals:
        found = evaluate_arrival(schedules[intersection], VehicleArrival(vehicle, intersection, seconds(arrived)))
        lines.append(f"{vehicle}: {found.signal_color}, cross at {clock(found.next_crossing_time)},"
                     f" wait {found.wait_seconds} s")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def unpadded(line):
    """A line with its clock hours written without a leading zero: 07:00:27 and 7:00:27 are the same time."""
    return re.sub(r"\b0(\d:\d\d:\d\d)", r"\1", line)


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [unpadded(re.sub(r"\s+", " ", re.sub(r"\s*,\s*", ", ", line)).lower()) for line in got]
    for line, want in zip(got, expected):
        if line != unpadded(want.lower()):
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every arrival's light, crossing time and wait are right"}
