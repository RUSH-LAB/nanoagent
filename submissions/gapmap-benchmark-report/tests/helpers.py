"""A task, its answer key, its gold output and the verdict on an output, as the host would run them."""

from __future__ import annotations

import copy
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import BenchmarkInput, BenchmarkOutput, Dataset, PinOutput
from plugin import pin_benchmark

TASK = "benchmark-report"
DATASETS = [dataset.value for dataset in Dataset]
# The README's suggested queries, min_runs 1 and 3 for every dataset: the RUSH Lab runs use these.
QUERIES = {dataset: [1, 3] for dataset in DATASETS}
WORKSPACE = Path(".")  # the tools take the workspace and leave it untouched
PINNED = object()  # the verdict's default reference: the task's own answer key


def task_for(dataset: str, min_runs: int) -> dict:
    return {"dataset": dataset, "min_runs": min_runs}


def pin_for(task: dict):
    return pin_benchmark(build_output(task, BenchmarkInput), WORKSPACE)


def gold(task: dict) -> dict:
    return plain_output(pin_for(task).expected)


def reference_for(task: dict):
    """The task's answer key, built from plain JSON as the verifier's sandbox builds it."""
    return build_output(plain_output(pin_for(task)), PinOutput)


def verdict(task: dict, output: dict, reference=PINNED, workspace: str = ".") -> dict:
    """The verdict, with every value built from plain JSON as the verifier's sandbox builds it."""
    reference = reference_for(task) if reference is PINNED else reference
    return verifier.verify_task(TASK, build_output(task, BenchmarkInput), build_output(output, BenchmarkOutput), reference, workspace)


def with_fields(output: dict, changes: dict) -> dict:
    """``output`` with fields replaced, {(corpus_size, "lsh.peak_mb" or "speedup_pct"): value}."""
    changed = copy.deepcopy(output)
    rows = {row["corpus_size"]: row for row in changed["rows"]}
    for (size, field), value in changes.items():
        owner, _, key = field.rpartition(".")
        (rows[size][owner] if owner else rows[size])[key] = value
    return changed


def failed(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is False]


def unchecked(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is None]
