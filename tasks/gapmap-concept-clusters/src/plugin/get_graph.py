"""get_graph: a dataset's concepts and similarity edges for the agent, exactly as stored. One tool, not two:
each call costs about 15 s of NanoAgent sandbox overhead."""

from __future__ import annotations

from pathlib import Path

from contract import DatasetInput, GraphOutput
from plugin.datasets import edge_list, load


def get_graph(given: DatasetInput, workspace: Path) -> GraphOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    concepts, edges = load(given.dataset)
    return GraphOutput(concepts=list(concepts), edges=edge_list(edges))
