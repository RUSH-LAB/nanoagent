"""Use case 001 of path-probe: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/path-probe/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'case': 'quarry', 'route': ['A', 'B', 'D', 'E'], 'cost': 9}


def check(run):
    workspace = Path(run) / "workspace"
    path = Path(workspace) / "answer.json"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except OSError as exc:
        return {"correct": False, "reason": f"answer.json could not be read: {exc}"}
    except UnicodeDecodeError as exc:
        return {"correct": False, "reason": f"answer.json is not valid UTF-8: {exc}"}

    try:
        answer = json.loads(text)
    except json.JSONDecodeError as exc:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {exc}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "the answer refused the task"}

    if "case" not in answer:
        return {"correct": False, "reason": "the answer has no case"}
    if answer["case"] != EXPECTED["case"]:
        return {"correct": False, "reason": f"the answer is for {answer['case']!r}, not {EXPECTED['case']!r}"}

    route = answer.get("route")
    if route is None:
        return {"correct": False, "reason": "the answer has no route"}
    if not isinstance(route, list):
        return {"correct": False, "reason": "the route must be an array of node names"}
    if not route:
        return {"correct": False, "reason": "the route must name at least one node"}
    if not all(isinstance(node, str) for node in route):
        return {"correct": False, "reason": "every node in the route must be a name"}
    if len(route) > 100:
        return {"correct": False, "reason": f"the route must cross at most 100 nodes, not {len(route)}"}
    if len(set(route)) != len(route):
        return {"correct": False, "reason": "the route passes through a node twice"}
    if route[0] != "A":
        return {"correct": False, "reason": f"the route starts at {route[0]}, not A"}
    if route[-1] != "E":
        return {"correct": False, "reason": f"the route ends at {route[-1]}, not E"}

    links = {
        ("A", "B"): 3, ("B", "A"): 3,
        ("A", "C"): 3, ("C", "A"): 3,
        ("B", "D"): 4, ("D", "B"): 4,
        ("C", "D"): 4, ("D", "C"): 4,
        ("D", "E"): 2, ("E", "D"): 2,
        ("A", "E"): 10, ("E", "A"): 10,
        ("C", "F"): 1, ("F", "C"): 1,
    }

    walked = 0
    for tail, head in zip(route, route[1:]):
        edge = links.get((tail, head))
        if edge is None:
            return {"correct": False, "reason": f"the route steps from {tail} to {head}, and the map has no such link"}
        walked += edge

    if "cost" not in answer:
        return {"correct": False, "reason": "the answer has no cost"}
    if walked != answer["cost"]:
        return {"correct": False, "reason": f"the route costs {walked}, not the {answer['cost']} claimed"}

    def lowest_cost(costs, start, goal):
        nodes = {node for pair in costs for node in pair}
        if start not in nodes or goal not in nodes:
            return None
        far = {node: None for node in nodes}
        far[start] = 0
        left = set(nodes)
        while left:
            reached = [node for node in left if far[node] is not None]
            if not reached:
                break
            here = min(reached, key=lambda node: far[node])
            left.discard(here)
            for head in left:
                cost = costs.get((here, head))
                if cost is None:
                    continue
                through = far[here] + cost
                if far[head] is None or through < far[head]:
                    far[head] = through
        return far[goal]

    best = lowest_cost(links, "A", "E")
    if best is None:
        return {"correct": False, "reason": "the map has no route from A to E"}
    if walked > best:
        return {"correct": False, "reason": f"the route is real but costs {walked}, and the map allows {best}"}

    return {"correct": True, "reason": f"{' '.join(route)} costs {walked}, which is as cheap as the map allows"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
