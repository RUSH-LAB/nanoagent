"""Use case 001 of concept-cooccurrence-query: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/concept-cooccurrence-query/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'pairs': [{'a': 'alpha', 'b': 'beta'}, {'a': 'beta', 'b': 'gamma'}]},
 'candidates/edge-cases-k3-m16-q8/edge-cases-w16-d1.json': {'sketch_id': 'edge-cases-w16-d1',
                                                            'dataset': 'edge-cases',
                                                            'width': 16,
                                                            'depth': 1,
                                                            'min_count': 3,
                                                            'candidates': [['beta', 'gamma', 4],
                                                                           ['alpha', 'beta', 3]]},
 'ledgers/edge-cases-k3-m16-q8.json': {'dataset': 'edge-cases',
                                       'min_count': 3,
                                       'memory_budget': 16,
                                       'query_budget': 8,
                                       'sketches': [{'sketch_id': 'edge-cases-w16-d1',
                                                     'width': 16,
                                                     'depth': 1,
                                                     'charged': 16}],
                                       'counts': [{'sketch_id': 'edge-cases-w16-d1',
                                                   'start_rank': 1,
                                                   'count': 2,
                                                   'counted': [['beta', 'gamma'], ['alpha', 'beta']],
                                                   'skipped': 0,
                                                   'qualifying': [{'a': 'beta', 'b': 'gamma', 'count': 4},
                                                                  {'a': 'alpha', 'b': 'beta', 'count': 3}]}]}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    ws = Path(workspace)
    answer_path = ws / "answer.json"

    # 1. Load and validate answer.json
    if not answer_path.is_file():
        return {"correct": False, "reason": "answer.json is missing"}
    try:
        answer = json.loads(answer_path.read_text())
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if isinstance(answer, dict) and "refused" in answer:
        return {"correct": False, "reason": "agent refused the task"}

    # 2. Parse pairs
    if not isinstance(answer, dict) or "pairs" not in answer:
        return {"correct": False, "reason": "answer.json lacks a 'pairs' list"}
    pairs = answer["pairs"]
    if not isinstance(pairs, list):
        return {"correct": False, "reason": "'pairs' is not a list"}

    submitted = set()
    for p in pairs:
        if not isinstance(p, dict) or "a" not in p or "b" not in p:
            return {"correct": False, "reason": "a pair is not a dict with 'a' and 'b'"}
        a, b = p["a"], p["b"]
        if not isinstance(a, str) or not isinstance(b, str):
            return {"correct": False, "reason": "pair concepts are not strings"}
        if a == b:
            return {"correct": False, "reason": f"pair ({a!r}, {b!r}) pairs a concept with itself"}
        submitted.add((min(a, b), max(a, b)))
    if len(submitted) != len(pairs):
        return {"correct": False, "reason": "a pair is submitted twice (order-insensitive)"}

    # Reference truth for this case
    truth = {("alpha", "beta"): 3, ("beta", "gamma"): 4}

    # 3. Precision: every submitted pair must be among the reference pairs
    for pair in submitted:
        if pair not in truth:
            return {"correct": False, "reason": f"pair {pair} does not qualify"}

    # 4. Read ledger
    ledger_path = ws / "ledgers" / "edge-cases-k3-m16-q8.json"
    ledger = None
    if ledger_path.is_file():
        try:
            ledger = json.loads(ledger_path.read_text())
        except Exception:
            ledger = None

    if ledger is None:
        if submitted:
            return {"correct": False, "reason": "no ledger for this task, so no submitted pair was counted"}
        else:
            return {"correct": False, "reason": "no ledger, but the reference has qualifying pairs"}

    # 5. Validate ledger header
    if not isinstance(ledger, dict) or not all(k in ledger for k in ("dataset", "min_count", "memory_budget", "query_budget", "sketches", "counts")):
        return {"correct": False, "reason": "ledger is malformed"}
    if (ledger["dataset"], ledger["min_count"], ledger["memory_budget"], ledger["query_budget"]) != (
        "edge-cases", 3, 16, 8
    ):
        return {"correct": False, "reason": "ledger is for another dataset, min_count, memory_budget or query_budget"}

    # 6. Check sketch charges (exactly as verifier's charges_problem)
    built = set()
    memory_used = 0
    try:
        for call in ledger["sketches"]:
            sid = call["sketch_id"]
            w, d, charged = call["width"], call["depth"], call["charged"]
            expected_id = f"edge-cases-w{w}-d{d}"
            if sid != expected_id:
                return {"correct": False, "reason": f"ledger names sketch {sid} for another width or depth"}
            expected = 0 if sid in built else w * d
            if charged != expected:
                return {"correct": False, "reason": f"ledger charges sketch {sid} {charged} counters, not {expected}"}
            built.add(sid)
            memory_used += charged
    except Exception:
        return {"correct": False, "reason": "ledger sketches are malformed"}

    if memory_used > 16:
        return {"correct": False, "reason": f"sketches use {memory_used} counters, over the memory budget of 16"}

    # 7. Extract counted pairs and qualifying pairs
    try:
        counted_tuples = [tuple(pair) for call in ledger["counts"] for pair in call["counted"]]
        returned = {}
        for call in ledger["counts"]:
            for pair in call["qualifying"]:
                returned[(pair["a"], pair["b"])] = pair["count"]
    except Exception:
        return {"correct": False, "reason": "ledger counts are malformed"}

    # 8. Check counted pairs are distinct and within query budget
    if len(set(counted_tuples)) != len(counted_tuples):
        return {"correct": False, "reason": "the ledger counts a pair twice"}
    if len(counted_tuples) > 8:
        return {"correct": False, "reason": f"{len(counted_tuples)} distinct pairs were counted, over the query budget of 8"}

    # 9. Provenance: every submitted pair must have been returned as qualifying with the exact count
    for pair in submitted:
        if pair not in returned:
            return {"correct": False, "reason": f"pair {pair} was never returned as qualifying by count_pairs"}
        if returned[pair] != truth[pair]:
            return {"correct": False, "reason": f"pair {pair} was recorded with count {returned[pair]}, not its exact {truth[pair]}"}

    # 10. Recall: must find all qualifying pairs (min_recall = 1.0)
    if len(submitted) != len(truth):
        return {"correct": False, "reason": f"recall {len(submitted)/len(truth):.3f} is below min_recall 1.0"}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
