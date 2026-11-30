"""pin_benchmark, the answer key: a log's raw runs, the task's min_runs, and the output the rules give. It
refuses invalid data, or a min_runs out of range."""

from __future__ import annotations

from pathlib import Path

from contract import BenchmarkInput, BenchmarkOutput, MethodSummary, PinOutput, SizeRow
from plugin.datasets import load, run_list
from plugin.rules import min_runs_problem, report


def pin_benchmark(given: BenchmarkInput, workspace: Path) -> PinOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    problem = min_runs_problem(given.min_runs)
    if problem:
        raise ValueError(problem)
    runs = load(given.dataset)
    rows = [
        SizeRow(**{**row, "naive": MethodSummary(**row["naive"]), "lsh": MethodSummary(**row["lsh"])})
        for row in report(runs, given.min_runs)
    ]
    return PinOutput(
        dataset=given.dataset,
        min_runs=given.min_runs,
        runs=run_list(runs),
        expected=BenchmarkOutput(dataset=given.dataset, min_runs=given.min_runs, rows=rows),
    )
