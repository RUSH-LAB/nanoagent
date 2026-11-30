"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_CLUSTERS = "pin_clusters"
    GET_GRAPH = "get_graph"


class Task(Enum):
    CLUSTER_CONCEPTS = "cluster-concepts"


class Dataset(Enum):
    SMALL = "small"
    STANDARD = "standard"
    EDGE_CASES = "edge-cases"


DATASET = "Which bundled graph: small (simple cases), standard (realistic NLP concepts) or edge-cases (every boundary case)"
THRESHOLD = "The minimum score, 0 to 100 inclusive, for an edge to count"
CONCEPT = "A concept: lowercase words of a-z and 0-9 joined by single spaces"


@dataclass
class DatasetInput(Output):
    dataset: Annotated[Dataset, DATASET]


@dataclass
class ClusterInput(Output):
    dataset: Annotated[Dataset, DATASET]
    threshold: Annotated[int, THRESHOLD]


@dataclass
class Edge(Output):
    a: Annotated[str, "One end: a concept of the graph"]
    b: Annotated[str, "The other end: a concept of the graph, possibly a itself (a self-loop)"]
    score: Annotated[int, "The pair's similarity, an integer from 0 to 100"]


@dataclass
class GraphOutput(Output):
    concepts: Annotated[list[Annotated[str, CONCEPT]], "Every concept of the graph, unique and sorted ascending"]
    edges: Annotated[list[Edge], "The similarity edges, sorted by (a, b, score); a pair may be listed more than once, in either direction"]


@dataclass
class Cluster(Output):
    name: Annotated[str, "The cluster's first member, its alphabetically smallest"]
    members: Annotated[list[Annotated[str, CONCEPT]], "The cluster's concepts, unique and sorted ascending; at least one"]


@dataclass
class ClusterOutput(Output):
    dataset: Annotated[Dataset, "The task's dataset, copied unchanged"]
    threshold: Annotated[int, "The task's threshold, copied unchanged"]
    clusters: Annotated[list[Cluster], "Every cluster, singletons included, sorted by name ascending"]


@dataclass
class PinOutput(Output):
    dataset: Dataset
    threshold: int
    concepts: Annotated[list[str], "The graph's concepts, sorted ascending"]
    edges: Annotated[list[Edge], "The graph's edges, sorted by (a, b, score)"]
    expected: Annotated[ClusterOutput, "The output the rules give on this graph at this threshold"]


TOOLS = {
    Tool.PIN_CLUSTERS: (ClusterInput, PinOutput),
    Tool.GET_GRAPH: (DatasetInput, GraphOutput),
}
TASKS = {
    Task.CLUSTER_CONCEPTS: (ClusterInput, ClusterOutput),
}
