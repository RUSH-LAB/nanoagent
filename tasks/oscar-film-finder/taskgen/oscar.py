"""The five cases' shared solver and check (copied into tasks/oscar-film-finder/verifiers/oscar.py): the films that meet
a case's conditions, by the student's checks.expected over the saved facts (data.py), and the final reply's answer."""

import json
import re
from pathlib import Path

from checks import expected, folded
from contract import Award


def solve(first_year, last_year, won, not_won, nominated_not_won):
    """One line per film, ``Title (film year)``, by year then title; ``none`` when no film meets the conditions."""
    _, _, films = expected(first_year, last_year, *([Award(a) for a in awards] for awards in
                                                    (won, not_won, nominated_not_won)))
    return [f"{title} ({year})" for title, year in sorted(films, key=lambda f: (f[1], folded(f[0])))] or ["none"]


def key(line):
    """A film line compared as the student compares films: its title folded, and its year."""
    found = re.fullmatch(r"(.+?)\s*\((\d{4})\)", line.strip())
    return (folded(found[1]), int(found[2])) if found else (folded(line), None)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got, want = sorted(map(key, lines)), sorted(map(key, expected_lines))
    if got != want:
        missing = [line for line in expected_lines if key(line) not in got]
        wrong = [line for line in lines if key(line) not in want]
        return {"correct": False, "reason": f"the films are {expected_lines!r}, not {lines!r}: missing {missing!r}, "
                                            f"wrong {wrong!r}"}
    return {"correct": True, "reason": "exactly the films that meet the conditions"}
