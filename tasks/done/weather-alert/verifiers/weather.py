"""What every weather-alert verifier shares: the cities' local-day figures saved once from Open-Meteo's ERA5 archive
(by the task's generator, with the student's rules.aggregate over each city's wall-clock day), the student's
rules.evaluate of the person's conditions in the person's units, the answer's lines, and the check of the final reply."""

import json
import re
from pathlib import Path

from rules import Units, evaluate, metrics_from_plain, parse_conditions

WORDS = {"max_temp": "high", "min_temp": "low", "rain": "rain", "wind": "wind", "humidity": "humidity"}


def alert_lines(days, conditions, match, units):
    """One line per alert city, in the person's order, 'City: high 95.0, wind 9.3'; 'none' when no city alerts.
    days: the saved figures, one metrics_from_plain argument list per city."""
    expected = evaluate([metrics_from_plain(*day) for day in days], parse_conditions(conditions), match, Units(*units))
    if expected.unavailable:
        raise ValueError(f"a city lacks an hour of data: {expected.unavailable}")
    lines = [f"{alert.city}: " + ", ".join(f"{WORDS[name]} {value}" for name, value in alert.values.items())
             for alert in expected.alerts]
    return lines or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_alerts(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "the alert cities and their values match the archive"}
