"""get_runs: a benchmark log for the agent, exactly as stored. One tool, not two: each call costs about 15 s of
NanoAgent sandbox overhead."""

from __future__ import annotations

from pathlib import Path

from contract import DatasetInput, RunsOutput
from plugin.datasets import load, run_list


def get_runs(given: DatasetInput, workspace: Path) -> RunsOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    return RunsOutput(runs=run_list(load(given.dataset)))
