"""The submission's answer key (src/plugin/division.py): max_flow and certificate, unchanged."""

from collections import deque


def max_flow(capacity: dict[str, dict[str, int]], source: str, sink: str) -> tuple[int, set[str]]:
    """Edmonds-Karp: the maximum flow, and the nodes the source still reaches in the residual graph."""
    residual = {u: dict(edges) for u, edges in capacity.items()}
    for u, edges in capacity.items():
        for v in edges:
            residual.setdefault(v, {}).setdefault(u, 0)
    flow = 0
    while True:
        parent = {source: source}
        queue = deque([source])
        while queue and sink not in parent:
            u = queue.popleft()
            for v, room in residual[u].items():
                if room > 0 and v not in parent:
                    parent[v] = u
                    queue.append(v)
        if sink not in parent:
            return flow, set(parent)
        path, v = [], sink
        while v != source:
            path.append((parent[v], v))
            v = parent[v]
        push = min(residual[u][v] for u, v in path)
        for u, v in path:
            residual[u][v] -= push
            residual[v][u] += push
        flow += push


def certificate(data: dict, x: int) -> list[str] | None:
    """A group of teams proving team x is eliminated, or None when it is not."""
    names, wins, matrix = data["names"], data["wins"], data["matrix"]
    n = len(names)
    best = wins[x] + sum(matrix[x]) + data["outside"][x]
    others = [i for i in range(n) if i != x]
    beyond = [i for i in others if wins[i] > best]
    if beyond:
        top = min(beyond, key=lambda i: (-wins[i], names[i]))
        return [names[top]]
    capacity: dict[str, dict[str, int]] = {"s": {}}
    total = 0
    unlimited = sum(sum(row) for row in matrix) + 1
    for a in others:
        capacity[f"t{a}"] = {"t": best - wins[a]}
        for b in others:
            if a < b and matrix[a][b]:
                capacity["s"][f"g{a}-{b}"] = matrix[a][b]
                capacity[f"g{a}-{b}"] = {f"t{a}": unlimited, f"t{b}": unlimited}
                total += matrix[a][b]
    flow, reached = max_flow(capacity, "s", "t")
    if flow == total:
        return None
    return sorted(names[i] for i in others if f"t{i}" in reached)
