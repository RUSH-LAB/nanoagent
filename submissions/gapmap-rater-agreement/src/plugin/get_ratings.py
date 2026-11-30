"""get_ratings: a ratings table for the agent, exactly as stored. One tool, not two: each call costs about 15 s
of NanoAgent sandbox overhead."""

from __future__ import annotations

from pathlib import Path

from contract import DatasetInput, RatingsOutput
from plugin.datasets import gap_list, load


def get_ratings(given: DatasetInput, workspace: Path) -> RatingsOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    labels, raters, gaps = load(given.dataset)
    return RatingsOutput(labels=list(labels), raters=list(raters), gaps=gap_list(gaps))
