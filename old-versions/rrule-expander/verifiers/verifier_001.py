"""Use case 001 of rrule-expander: does occurrences.txt list exactly the right occurrences?

Its nonblank lines, stripped, must be EXPECTED in order.
"""

from pathlib import Path

EXPECTED = ["20260109T183000", "20260111T183000", "20260113T183000", "20260115T183000"]


def check(run):
    path = Path(run) / "workspace" / "occurrences.txt"
    if not path.is_file():
        return {"correct": False, "reason": "there is no occurrences.txt"}
    try:
        lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except UnicodeDecodeError as error:
        return {"correct": False, "reason": f"occurrences.txt is not text: {error}"}
    if lines != EXPECTED:
        return {"correct": False, "reason": f"occurrences.txt lists {lines}, not {EXPECTED}"}
    return {"correct": True, "reason": f"occurrences.txt lists the {len(EXPECTED)} right occurrences"}
