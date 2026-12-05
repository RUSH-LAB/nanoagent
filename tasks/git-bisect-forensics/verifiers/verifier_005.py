"""Use case 005 of git-bisect-forensics."""

from pathlib import Path

from culprit import check_culprits, solve

EXPECTED = solve(Path(__file__).parents[1] / "use-cases/files/005/csvsum.json")


def check(run):
    return check_culprits(run, EXPECTED)
