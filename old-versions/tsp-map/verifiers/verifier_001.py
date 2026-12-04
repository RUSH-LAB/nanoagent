"""Use case 001 of tsp-map: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/tsp-map/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'map': 'map-38', 'tour': [1, 2, 4, 5, 3], 'length': 822}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import itertools
    import json
    from pathlib import Path

    distances = [
        [0, 164, 165, 266, 266],
        [164, 0, 266, 164, 266],
        [165, 266, 0, 266, 165],
        [266, 164, 266, 0, 164],
        [266, 266, 165, 164, 0],
    ]
    n = 5

    shortest = min(
        sum(distances[t[i] - 1][t[(i + 1) % n] - 1] for i in range(n))
        for t in itertools.permutations(range(1, n + 1))
    )

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json is missing"}
    try:
        with answer_path.open() as f:
            answer = json.load(f)
    except Exception as e:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {e}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "The agent refused to answer"}

    for field in ("map", "tour", "length"):
        if field not in answer:
            return {"correct": False, "reason": f"answer.json is missing field '{field}'"}

    if answer["map"] != "map-38":
        return {"correct": False, "reason": f"map is {answer['map']!r}, not 'map-38'"}

    tour = answer["tour"]
    if not isinstance(tour, list) or len(tour) != n or not all(type(c) is int for c in tour):
        return {"correct": False, "reason": f"tour must be a list of exactly {n} city ids"}
    if sorted(tour) != list(range(1, n + 1)):
        return {"correct": False, "reason": f"tour is not a permutation of 1..{n}"}

    real_length = sum(
        distances[tour[i] - 1][tour[(i + 1) % n] - 1] for i in range(n)
    )

    if type(answer["length"]) is not int or answer["length"] != real_length:
        return {
            "correct": False,
            "reason": f"claimed length {answer['length']} is wrong; the tour is actually {real_length}",
        }

    if real_length != shortest:
        return {
            "correct": False,
            "reason": f"tour is {real_length} long, but the shortest is {shortest}",
        }

    return {"correct": True, "reason": "accepted as a shortest tour"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
