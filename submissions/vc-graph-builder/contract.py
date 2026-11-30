"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LOOKUP_COMPANIES = "lookup_companies"
    SAVE_GRAPH = "save_graph"
    PIN_GRAPH = "pin_graph"


class Task(Enum):
    BUILD_GRAPH = "build-graph"


class NodeKind(Enum):
    COMPANY = "Company"
    BATCH = "Batch"
    INDUSTRY = "Industry"
    LOCATION = "Location"


class Relation(Enum):
    IN_BATCH = "IN_BATCH"
    IN_INDUSTRY = "IN_INDUSTRY"
    LOCATED_IN = "LOCATED_IN"
    COMPETES_WITH = "COMPETES_WITH"


SLUG = "A company's directory slug, e.g. doordash"
NODE_ID = "A node id as lookup_companies gives it, e.g. company:doordash, batch:summer-2013, industry:consumer"


@dataclass
class GraphInput(Output):
    companies: Annotated[list[Annotated[str, SLUG]], "1 to 15 distinct company slugs"]


@dataclass
class Node(Output):
    id: Annotated[str, NODE_ID]
    kind: NodeKind
    name: Annotated[str, "The company's name, the batch (Summer 2013), the industry tag or the full location"]


@dataclass
class Edge(Output):
    source: Annotated[str, NODE_ID]
    relation: Relation
    target: Annotated[str, NODE_ID]


@dataclass
class GraphOutput(Output):
    nodes: Annotated[list[Node], "Every node of the graph, each once"]
    edges: Annotated[list[Edge], "Every edge of the graph, each once"]
    path: Annotated[str, "The saved graph file, relative to the workspace, as save_graph returned it"]


@dataclass
class LookupInput(Output):
    companies: Annotated[list[Annotated[str, SLUG]], "1 to 15 distinct company slugs"]


@dataclass
class CompanyFacts(Output):
    slug: str
    name: str
    batch: Annotated[str, "e.g. Summer 2013"]
    location: Annotated[str, "e.g. San Francisco, CA, USA"]
    industries: Annotated[list[str], "Its industry tags in order: the industry, then the sub-industry if it has one"]
    company_id: Annotated[str, NODE_ID]
    batch_id: Annotated[str, NODE_ID]
    location_id: Annotated[str, NODE_ID]
    industry_ids: Annotated[list[str], "The node id of each industry tag, in the same order"]


@dataclass
class LookupOutput(Output):
    companies: Annotated[list[CompanyFacts], "One entry per slug, in the order asked"]


@dataclass
class SaveInput(Output):
    nodes: list[Node]
    edges: list[Edge]


@dataclass
class SaveOutput(Output):
    path: Annotated[str, "The graph file, relative to the workspace"]
    node_count: int
    edge_count: int


TOOLS = {
    Tool.LOOKUP_COMPANIES: (LookupInput, LookupOutput),
    Tool.SAVE_GRAPH: (SaveInput, SaveOutput),
    Tool.PIN_GRAPH: (GraphInput, GraphOutput),
}
TASKS = {Task.BUILD_GRAPH: (GraphInput, GraphOutput)}
