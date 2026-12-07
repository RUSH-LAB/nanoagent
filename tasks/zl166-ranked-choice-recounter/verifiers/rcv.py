"""What every zl166-ranked-choice-recounter verifier checks: the final reply's last <answer> block gives the
elimination order and the winner of the instant-runoff count, as SKILL.md states. The count is the student's
(submissions/zl166-ranked-choice-recounter/src/plugin/recount.py, recount_election): a strict majority of the
ballots still counting wins, the last candidate left wins, and a tie for fewest eliminates the name last in A to Z
order."""

import csv
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def ballots_file(case, name):
    """The ballots of a CSV export: each row's choice columns after the first, blanks dropped."""
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return [[cell.strip() for cell in row[1:] if cell.strip()] for row in list(csv.reader(handle))[1:]]


def recount(candidates, ballots):
    """(eliminated in order, winner)."""
    active, eliminated = set(candidates), []
    while True:
        ordered = sorted(active)
        counts = {name: 0 for name in ordered}
        for ballot in ballots:
            choice = next((name for name in ballot if name in active), None)
            if choice is not None:
                counts[choice] += 1
        continuing = sum(counts.values())
        winner = next((name for name in ordered if counts[name] * 2 > continuing), None)
        if winner is not None or len(active) == 1:
            return eliminated, winner or ordered[0]
        fewest = min(counts.values())
        out = max(name for name in ordered if counts[name] == fewest)
        eliminated.append(out)
        active.remove(out)


def answer(candidates, ballots):
    """EXPECTED: "Eliminated: <names in order>" (or "none") and "Winner: <name>"."""
    eliminated, winner = recount(candidates, ballots)
    return [f"Eliminated: {', '.join(eliminated) or 'none'}", f"Winner: {winner}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer's two lines are exactly the elimination order and the winner, case ignored."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [", ".join(part.strip() for part in " ".join(line.split()).split(",")).casefold() for line in lines]
    if got != [line.casefold() for line in expected]:
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
