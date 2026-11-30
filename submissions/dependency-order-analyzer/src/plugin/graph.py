"""Kahn installation ordering and iterative DFS cycle extraction, without I/O."""

import heapq
from pathlib import Path

from contract import AnalysisOutput, ComponentOutput, GraphInput, InspectInput, ResultKind


def adjacency(graph: GraphInput) -> tuple[dict[str, list[str]], dict[str, int]]:
    names = graph.components
    if any(not name or name != name.strip() for name in names) or len(names) != len(set(names)):
        raise ValueError("component IDs must be unique, nonempty and have no surrounding whitespace")
    children = {name: [] for name in names}
    indegree = dict.fromkeys(names, 0)
    seen = set()
    for edge in graph.dependencies:
        source, target = edge.prerequisite, edge.dependent
        if source not in children or target not in children:
            raise ValueError("every dependency endpoint must be a declared component")
        if (source, target) in seen:
            raise ValueError("duplicate dependency edge")
        seen.add((source, target))
        children[source].append(target)
        indegree[target] += 1
    for neighbors in children.values():
        neighbors.sort()
    return children, indegree


def inspect_component(value: InspectInput, workspace: Path) -> ComponentOutput:
    children, _ = adjacency(value.graph)
    if value.component not in children:
        raise ValueError("the inspected component must be declared in the graph")
    return ComponentOutput(
        component=value.component,
        prerequisites=sorted(
            edge.prerequisite for edge in value.graph.dependencies if edge.dependent == value.component
        ),
        dependents=children[value.component],
    )


def find_cycle(children: dict[str, list[str]], remaining: set[str]) -> list[str]:
    """Extract a back-edge witness; recursion depth never depends on graph size."""
    finished = set()
    for start in sorted(remaining):
        if start in finished:
            continue
        path = [start]
        active = {start: 0}
        stack = [iter(children[start])]
        while stack:
            child = next(stack[-1], None)
            if child is None:
                finished.add(path[-1])
                del active[path.pop()]
                stack.pop()
            elif child in active:
                return path[active[child] :] + [child]
            elif child in remaining and child not in finished:
                active[child] = len(path)
                path.append(child)
                stack.append(iter(children[child]))
    raise RuntimeError("incomplete installation order must contain a directed cycle")


def analyze_dependencies(value: GraphInput, workspace: Path) -> AnalysisOutput:
    children, indegree = adjacency(value)
    ready = [name for name, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        component = heapq.heappop(ready)
        order.append(component)
        for dependent in children[component]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(ready, dependent)
    if len(order) == len(children):
        return AnalysisOutput(kind=ResultKind.ORDER, order=order, cycle=[])
    cycle = find_cycle(children, {name for name, degree in indegree.items() if degree > 0})
    return AnalysisOutput(kind=ResultKind.CYCLE, order=[], cycle=cycle)
