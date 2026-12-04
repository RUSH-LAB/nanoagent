"""Use case 001 of secret-santa-matcher: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/secret-santa-matcher/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'status': 'assigned',
 'pairs': [{'giver': 'Cyd', 'receiver': 'Rosa'},
           {'giver': 'Dev', 'receiver': 'Nora'},
           {'giver': 'Finn', 'receiver': 'Gia'},
           {'giver': 'Gia', 'receiver': 'Cyd'},
           {'giver': 'Iris', 'receiver': 'Yusuf'},
           {'giver': 'Nora', 'receiver': 'Iris'},
           {'giver': 'Rosa', 'receiver': 'Dev'},
           {'giver': 'Yusuf', 'receiver': 'Finn'}]}


def check(run):
    workspace = Path(run) / "workspace"
    people = [
        "Dev", "Nora", "Iris", "Yusuf", "Rosa", "Finn", "Gia", "Cyd"
    ]
    allowed = {
        "Dev": {"Nora", "Iris", "Yusuf", "Rosa", "Finn", "Gia"},
        "Nora": {"Dev", "Iris", "Finn", "Gia"},
        "Iris": {"Nora", "Yusuf", "Finn", "Gia", "Cyd"},
        "Yusuf": {"Dev", "Iris", "Finn", "Gia", "Cyd"},
        "Rosa": {"Dev", "Finn", "Gia", "Cyd"},
        "Finn": {"Dev", "Nora", "Iris", "Rosa", "Gia", "Cyd"},
        "Gia": {"Dev", "Nora", "Iris", "Yusuf", "Rosa", "Finn", "Cyd"},
        "Cyd": {"Nora", "Iris", "Yusuf", "Rosa", "Finn"},
    }

    try:
        data = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except Exception:
        return {"correct": False, "reason": "answer.json is missing or not valid JSON"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if data.get("status") == "refused" or "refused" in data:
        return {"correct": False, "reason": "the answer refused the task"}

    expected_status = EXPECTED["status"]
    if data.get("status") != expected_status:
        if data.get("status") == "impossible":
            return {"correct": False, "reason": "the group is possible; a valid assignment exists, so status cannot be 'impossible'"}
        return {"correct": False, "reason": f"status must be {expected_status!r}, got {data.get('status')!r}"}

    pairs = data.get("pairs")
    if not isinstance(pairs, list):
        return {"correct": False, "reason": "pairs must be a list"}

    if len(pairs) != len(people):
        return {"correct": False, "reason": f"pairs must contain one pair for each of the {len(people)} people"}

    giver_to = {}
    receiver_count = {p: 0 for p in people}

    for pair in pairs:
        if not isinstance(pair, dict):
            return {"correct": False, "reason": "each pair must be an object with giver and receiver"}

        giver = pair.get("giver")
        receiver = pair.get("receiver")

        if not isinstance(giver, str) or not isinstance(receiver, str):
            return {"correct": False, "reason": "each pair must have string giver and receiver"}

        if giver not in people or receiver not in people:
            return {"correct": False, "reason": f"unknown person in pair {giver!r} -> {receiver!r}"}

        if giver in giver_to:
            return {"correct": False, "reason": f"{giver} gives more than once"}

        giver_to[giver] = receiver
        receiver_count[receiver] += 1

    for person in people:
        if receiver_count[person] == 0:
            return {"correct": False, "reason": f"{person} never receives a gift"}
        if receiver_count[person] > 1:
            return {"correct": False, "reason": f"{person} receives more than once"}

    for giver, receiver in giver_to.items():
        if giver == receiver:
            return {"correct": False, "reason": f"{giver} gives to themself"}
        if receiver not in allowed[giver]:
            return {"correct": False, "reason": f"{giver} gives to {receiver}, which their allowed list excludes"}

    start = people[0]
    seen = set()
    current = start

    while current not in seen:
        seen.add(current)
        current = giver_to[current]

    if len(seen) != len(people) or current != start:
        return {"correct": False, "reason": "assignment is not a single cycle through everyone"}

    return {"correct": True, "reason": "valid assignment for all 8 people in one cycle"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
