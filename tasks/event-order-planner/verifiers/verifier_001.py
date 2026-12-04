"""Use case 001 of event-order-planner: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/event-order-planner/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'status': 'ordered', 'order': ['G', 'T', 'N', 'J', 'W', 'R']}


def check(run):
    # The graph for this case (g18) is fixed.
    workspace = Path(run) / "workspace"
    prerequisites = {
        "G": [],
        "J": ["G"],
        "N": ["G", "T"],
        "R": ["J", "W"],
        "T": [],
        "W": ["N"],
    }
    events = set(prerequisites.keys())

    # The graph has a valid order, so expected status is "ordered".
    expected_status = "ordered"

    answer_path = Path(workspace) / "answer.json"

    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is missing or not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must contain a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "answer is refused"}
    if set(answer) != {"status", "order"}:
        return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not ['order', 'status']"}

    status = answer.get("status")
    order = answer.get("order", []) if isinstance(answer, dict) else None

    if not isinstance(status, str):
        return {"correct": False, "reason": "status must be a string"}

    if status != expected_status:
        # Since g18 has a valid order, any other status is wrong.
        if status in {"no_graph_found", "no_valid_order"}:
            # But still enforce empty order for those statuses.
            if order:
                return {"correct": False, "reason": f"status is {status!r} but order must be empty"}
            return {"correct": False, "reason": f"{expected_status} is expected, but status is {status!r}"}
        return {"correct": False, "reason": f"unexpected status {status!r}"}

    # Now status is "ordered", verify the order.
    if not isinstance(order, list):
        return {"correct": False, "reason": "order must be a list"}

    # Check every event appears exactly once.
    from collections import Counter
    counts = Counter(order)
    unknown = [e for e in order if e not in events]
    repeated = [e for e, c in counts.items() if c > 1]
    missing = list(events - set(order))
    if unknown or repeated or missing:
        parts = []
        if unknown:
            parts.append(f"unknown events: {sorted(unknown)}")
        if repeated:
            parts.append(f"repeated events: {sorted(repeated)}")
        if missing:
            parts.append(f"missing events: {sorted(missing)}")
        return {"correct": False, "reason": "order must contain each event exactly once; " + "; ".join(parts)}

    # Check prerequisite ordering.
    position = {event: i for i, event in enumerate(order)}
    for after, needs in prerequisites.items():
        for before in needs:
            if position[before] > position[after]:
                return {"correct": False, "reason": f"prerequisite {before!r} appears after {after!r}"}

    return {"correct": True, "reason": "valid order"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
