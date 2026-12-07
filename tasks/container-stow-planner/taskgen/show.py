"""Prints candidate seeds' answers and the misreadings each catches. Run from the repo root with .venv/bin/python."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import build_case, profile  # noqa: E402
from verifier.rules import broken_lines  # noqa: E402

for seed in map(int, sys.argv[1:]):
    case = build_case(seed)
    right, caught = profile(case)
    print(seed, "right", sorted(right), "caught", caught)
    print("   broken:", broken_lines(case, case.draft))
    print("   kinds:", [(c.id, c.kind.value, c.weight, c.discharge_port) for c in case.containers])
