"""The bundled benchmark logs, data/<dataset>/runs.json, read and checked for every tool, and built into the
contract classes the tools return. rules.runs_problem finds what is wrong and this module raises it: the
verifier judges the runs the answer key pinned, and never reads these files."""

from __future__ import annotations

import json
from pathlib import Path

from contract import Dataset, Run
from plugin.rules import runs_problem

DATA = Path(__file__).resolve().parent / "data"
KEYS = {"run_id", "method", "corpus_size", "status", "wall_ms", "peak_mb", "tokens"}


def load(dataset: Dataset) -> list[dict]:
    """A log's runs, as stored, each checked: a malformed file, an unknown method or status, a measurement
    that is not a positive int (a bool included), or a run id repeated or out of order raises."""
    data = json.loads((DATA / dataset.value / "runs.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"runs"} or not isinstance(data["runs"], list):
        raise TypeError(f"{dataset.value}/runs.json must be {{runs: [...]}}")
    runs = data["runs"]
    if not all(isinstance(run, dict) and set(run) == KEYS for run in runs):
        raise TypeError(f"{dataset.value}/runs.json: every run must be {{{', '.join(sorted(KEYS))}}}")
    problem = runs_problem(runs)
    if problem:
        raise ValueError(f"the {dataset.value} dataset: {problem}")
    return runs


def run_list(runs: list[dict]) -> list[Run]:
    return [Run(**run) for run in runs]
