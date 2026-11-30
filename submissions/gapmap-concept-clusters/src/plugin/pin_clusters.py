"""pin_clusters, the answer key: a dataset's concepts and edges, the threshold, and the output the rules give.
It refuses an invalid graph or a threshold outside 0 to 100."""

from __future__ import annotations

from pathlib import Path

from contract import Cluster, ClusterInput, ClusterOutput, PinOutput
from plugin.datasets import edge_list, load
from plugin.rules import clusters, threshold_problem


def pin_clusters(given: ClusterInput, workspace: Path) -> PinOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    problem = threshold_problem(given.threshold)
    if problem:
        raise ValueError(problem)
    concepts, edges = load(given.dataset)
    expected = clusters(concepts, edges, given.threshold)
    return PinOutput(
        dataset=given.dataset,
        threshold=given.threshold,
        concepts=list(concepts),
        edges=edge_list(edges),
        expected=ClusterOutput(
            dataset=given.dataset,
            threshold=given.threshold,
            clusters=[Cluster(name=cluster["name"], members=cluster["members"]) for cluster in expected],
        ),
    )
