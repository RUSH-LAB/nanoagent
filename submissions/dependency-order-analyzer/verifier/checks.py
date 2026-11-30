"""Independent certificate checks: no solver imports or graph search required."""

from itertools import pairwise

from contract import ResultKind


def verdict(valid, message, **details):
    return {"valid": valid, "score": float(valid), "message": message, "details": details}


def read_graph(value):
    if value is None:
        raise ValueError("graph input is required")
    names = set()
    for name in value.components:
        if not name.strip() or name.strip() != name or name in names:
            raise ValueError("component IDs must be unique, nonempty and have no surrounding whitespace")
        names.add(name)
    edges = set()
    for edge in value.dependencies:
        pair = (edge.prerequisite, edge.dependent)
        if pair[0] not in names or pair[1] not in names:
            raise ValueError("dependency endpoint is not a declared component")
        if pair in edges:
            raise ValueError("duplicate dependency edge")
        edges.add(pair)
    return names, edges


def check_analysis(arguments, output):
    try:
        names, edges = read_graph(arguments)
    except ValueError as error:
        return verdict(False, str(error))
    if output is None:
        return verdict(False, "output is required")
    if output.kind == ResultKind.ORDER:
        if output.cycle:
            return verdict(False, "order results must have an empty cycle field")
        if len(output.order) != len(names) or set(output.order) != names:
            return verdict(False, "installation order must contain every component exactly once")
        positions = {name: index for index, name in enumerate(output.order)}
        violation = min((edge for edge in edges if positions[edge[0]] >= positions[edge[1]]), default=None)
        if violation is not None:
            return verdict(False, "prerequisite must precede dependent", edge=list(violation))
        return verdict(True, "complete installation order respects every dependency", component_count=len(names))
    if output.kind == ResultKind.CYCLE:
        if output.order:
            return verdict(False, "cycle results must have an empty order field")
        cycle = output.cycle
        if len(cycle) < 2 or cycle[0] != cycle[-1]:
            return verdict(False, "cycle must close by repeating its first component last")
        if len(set(cycle[:-1])) != len(cycle) - 1:
            return verdict(False, "cycle components must be distinct except for the closing repetition")
        if not set(cycle) <= names:
            return verdict(False, "cycle contains an undeclared component")
        for source, target in pairwise(cycle):
            if (source, target) not in edges:
                return verdict(False, "cycle step is not an actual directed dependency edge", edge=[source, target])
        return verdict(True, "directed cycle proves installation is impossible", cycle_edge_count=len(cycle) - 1)
    return verdict(False, "unknown result kind")


def check_component(arguments, output):
    try:
        names, edges = read_graph(arguments.graph)
    except ValueError as error:
        return verdict(False, str(error))
    if arguments.component not in names:
        return verdict(False, "inspected component must be declared")
    if output is None:
        return verdict(False, "output is required")
    prerequisites = sorted(source for source, target in edges if target == arguments.component)
    dependents = sorted(target for source, target in edges if source == arguments.component)
    if (
        output.component != arguments.component
        or output.prerequisites != prerequisites
        or output.dependents != dependents
    ):
        return verdict(False, "component neighbors differ from the supplied graph")
    return verdict(True, "all immediate prerequisites and dependents match")
