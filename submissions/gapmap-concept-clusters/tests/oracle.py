"""An independent implementation of the rules, written from the task's instructions alone by breadth-first
search (the plugin uses union-find, and this imports nothing of it), so the tests compare two readings of the
same rules."""

from collections import deque


def oracle(concepts, edges, threshold):
    """The clusters, [{name, members}], for a graph's concepts and raw edges [{a, b, score}]."""
    neighbours = {concept: set() for concept in concepts}
    for edge in edges:
        if edge["score"] >= threshold and edge["a"] != edge["b"]:
            neighbours[edge["a"]].add(edge["b"])
            neighbours[edge["b"]].add(edge["a"])
    seen = set()
    found = []
    for start in concepts:
        if start in seen:
            continue
        seen.add(start)
        component, queue = [], deque([start])
        while queue:
            concept = queue.popleft()
            component.append(concept)
            for neighbour in neighbours[concept] - seen:
                seen.add(neighbour)
                queue.append(neighbour)
        found.append(sorted(component))
    found.sort(key=lambda members: members[0])
    return [{"name": members[0], "members": members} for members in found]
